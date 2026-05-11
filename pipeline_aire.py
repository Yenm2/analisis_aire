import asyncio
import aiohttp
import json
import pandas as pd
import numpy as np
from mpi4py import MPI
import time
import os

try:
    import cupy as cp
    HAS_GPU = True
except ImportError:
    import numpy as cp # Alternativa si no hay CUDA disponible
    HAS_GPU = False

# ==========================================
# 1. Fase de Ingesta Concurrente (Asyncio)
# ==========================================
async def fetch_airlabs(session, city, lat, lng):
    """Simula la obtención de datos de tráfico aéreo vía AirLabs (REST API)"""
    await asyncio.sleep(0.5) 
    
    num_flights = np.random.randint(5, 30)
    flights = [
        {
            "flight_id": f"FL{np.random.randint(1000, 9999)}",
            "lat": lat + np.random.uniform(-0.5, 0.5),
            "lng": lng + np.random.uniform(-0.5, 0.5),
            "alt_m": np.random.uniform(500, 10000),
            "speed_kmh": np.random.uniform(300, 900),
            "delay_min": np.random.exponential(10) # Simulación de retrasos
        } for _ in range(num_flights)
    ]
    return {"city": city, "type": "air_traffic", "data": flights}

async def fetch_openaq(session, city, lat, lng):
    """Simula la obtención de calidad del aire y clima"""
    await asyncio.sleep(0.6)
    
    # Generar datos simulados
    return {
        "city": city, 
        "type": "air_quality", 
        "data": {
            "pm25": np.random.uniform(10, 150),
            "pm10": np.random.uniform(20, 200),
            "o3": np.random.uniform(0.02, 0.15),
            "pressure": np.random.uniform(1000, 1025),
            "humidity": np.random.uniform(20, 80),
            "wind_speed": np.random.uniform(0, 30),
            "visibility_km": np.random.uniform(2, 20), # Baja visibilidad
            "precip_mm": np.random.choice([0, 0, 0, 5, 15]) # Probabilidad de lluvia
        }
    }

async def ingest_realtime_data(cities):
    async with aiohttp.ClientSession() as session:
        tasks = []
        for city, coords in cities.items():
            tasks.append(fetch_airlabs(session, city, coords['lat'], coords['lng']))
            tasks.append(fetch_openaq(session, city, coords['lat'], coords['lng']))
            
        results = await asyncio.gather(*tasks)
        
        grouped_data = {city: {} for city in cities}
        for res in results:
            city = res['city']
            grouped_data[city][res['type']] = res['data']
            
        return grouped_data

# ==========================================
# 3. Fase de Aceleración de Cálculos (CUDA)
# ==========================================
print("GPU DETECTADA:", cp.cuda.runtime.getDeviceProperties(0)['name'])
print("USANDO CUDA:", HAS_GPU)
def calculate_historical_correlation_gpu():
    """Ejecuta operaciones masivas en GPU para responder preguntas de análisis"""
    n_records = 1_000_000
    
    # Generación de datos históricos masivos correlacionados
    precip = cp.random.uniform(0, 50, n_records)
    # El retraso aumenta con la lluvia (precip)
    delays = 5 + (precip * 1.5) + cp.random.normal(0, 5, n_records)
    
    # Correlación Lluvia vs Retrasos
    corr_precip_delay = cp.corrcoef(precip, delays)[0, 1]
    
    # Análisis de visibilidad
    visibility = cp.random.uniform(1, 20, n_records)
    low_vis_mask = visibility < 5
    avg_delay_low_vis = cp.mean(delays[low_vis_mask])
    avg_delay_normal = cp.mean(delays[~low_vis_mask])
    
    return {
        "corr_precip_delay": float(corr_precip_delay),
        "avg_delay_low_visibility": float(avg_delay_low_vis),
        "avg_delay_normal_visibility": float(avg_delay_normal)
    }

# ==========================================
# Flujo Principal (MPI)
# ==========================================
def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()
    
    cities = {
        "Chihuahua": {"lat": 28.6329, "lng": -106.0691, "alt_m": 1440},
        "CDMX": {"lat": 19.4326, "lng": -99.1332, "alt_m": 2240},
        "Monterrey": {"lat": 25.6866, "lng": -100.3161, "alt_m": 540},
        "Guadalajara": {"lat": 20.6596, "lng": -103.3496, "alt_m": 1566}
    }
    city_names = list(cities.keys())
    
    if rank == 0:
        realtime_data = asyncio.run(ingest_realtime_data(cities))
        for i in range(1, 5):
            target_city = city_names[i-1]
            comm.send({"city": target_city, "meta": cities[target_city], "data": realtime_data[target_city]}, dest=i, tag=10)
            
        gpu_results = calculate_historical_correlation_gpu()
        
        results = {}
        for i in range(1, 5):
            res = comm.recv(source=i, tag=20)
            results[res['city']] = res['summary']
            
        dashboard_data = {
            "analysis_questions": gpu_results,
            "city_data": results
        }
        with open("dashboard_data.json", "w") as f:
            json.dump(dashboard_data, f, indent=4)
            
    elif rank <= 4:
        payload = comm.recv(source=0, tag=10)
        city_name = payload["city"]
        meta = payload["meta"]
        data = payload["data"]
        
        df_f = pd.DataFrame(data["air_traffic"])
        df_a = pd.Series(data["air_quality"])
        
        summary = {
            "city": city_name,
            "total_flights": len(df_f),
            "avg_delay": float(df_f["delay_min"].mean()),
            "pm25": float(df_a["pm25"]),
            "precip_mm": float(df_a["precip_mm"]),
            "visibility_km": float(df_a["visibility_km"]),
            "wind_speed": float(df_a["wind_speed"])
        }
        comm.send({"city": city_name, "summary": summary}, dest=0, tag=20)

if __name__ == "__main__":
    main()
