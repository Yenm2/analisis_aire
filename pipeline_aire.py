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
    import numpy as cp # Fallback if no CUDA available
    HAS_GPU = False

# ==========================================
# 1. Fase de Ingesta Concurrente (Asyncio)
# ==========================================
async def fetch_airlabs(session, city, lat, lng):
    """Simula la obtención de datos de tráfico aéreo vía AirLabs (REST API)"""
    # En un entorno real se usaría: await session.get(f'https://airlabs.co/api/v9/flights?api_key=X&bbox={...}')
    await asyncio.sleep(0.5) # Simular latencia de red
    
    # Generar datos simulados para demostración
    num_flights = np.random.randint(5, 30)
    flights = [
        {
            "flight_id": f"FL{np.random.randint(1000, 9999)}",
            "lat": lat + np.random.uniform(-0.5, 0.5),
            "lng": lng + np.random.uniform(-0.5, 0.5),
            "alt_m": np.random.uniform(500, 10000),
            "speed_kmh": np.random.uniform(300, 900)
        } for _ in range(num_flights)
    ]
    return {"city": city, "type": "air_traffic", "data": flights}

async def fetch_openaq(session, city, lat, lng):
    """Simula la obtención de calidad del aire vía OpenAQ/ThingSpeak"""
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
            "wind_speed": np.random.uniform(0, 30)
        }
    }

async def ingest_realtime_data(cities):
    """Orquesta las peticiones concurrentes a todas las APIs para las 4 ciudades"""
    async with aiohttp.ClientSession() as session:
        tasks = []
        for city, coords in cities.items():
            tasks.append(fetch_airlabs(session, city, coords['lat'], coords['lng']))
            tasks.append(fetch_openaq(session, city, coords['lat'], coords['lng']))
            
        results = await asyncio.gather(*tasks)
        
        # Agrupar los resultados por ciudad
        grouped_data = {city: {} for city in cities}
        for res in results:
            city = res['city']
            grouped_data[city][res['type']] = res['data']
            
        return grouped_data

# ==========================================
# 3. Fase de Aceleración de Cálculos (CUDA)
# ==========================================
def calculate_historical_correlation_gpu():
    """Ejecuta operaciones masivas en GPU para calcular correlaciones e identificar anomalías"""
    print(f"[GPU Worker] Iniciando análisis acelerado {'con' if HAS_GPU else 'SIN'} CUDA...")
    
    # Simular un historial de 1 millón de registros (Tráfico vs Calidad Aire)
    n_records = 1_000_000
    
    # Arreglos masivos en GPU (altitud de vuelo, pm25, velocidad del viento)
    altitudes = cp.random.uniform(500, 10000, n_records)
    pm25_levels = cp.random.uniform(10, 200, n_records)
    wind_speed = cp.random.uniform(0, 50, n_records)
    
    # Cálculo de anomalías (Ej: PM2.5 > 100 y Altitud < 2000)
    anomalies_mask = (pm25_levels > 100) & (altitudes < 2000)
    total_anomalies = cp.sum(anomalies_mask)
    
    # Correlación espacial: descenso de calidad del aire con baja altitud
    # Se utiliza cp.corrcoef masivamente
    correlation_matrix = cp.corrcoef(altitudes, pm25_levels)
    corr_alt_pm25 = correlation_matrix[0, 1]
    
    # Transferir resultados de GPU a CPU
    return {
        "historico_records": n_records,
        "anomalias_detectadas": int(total_anomalies),
        "correlacion_altitud_pm25": float(corr_alt_pm25)
    }

# ==========================================
# Flujo Principal (MPI)
# ==========================================
def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()
    
    if size < 5:
        if rank == 0:
            print("Error: Se requieren al menos 5 procesos MPI (1 Root + 4 Trabajadores). Ejecuta con mpiexec -n 5.")
        return

    # Catálogo de ciudades
    cities = {
        "Chihuahua": {"lat": 28.6329, "lng": -106.0691, "alt_m": 1440},
        "CDMX": {"lat": 19.4326, "lng": -99.1332, "alt_m": 2240},
        "Monterrey": {"lat": 25.6866, "lng": -100.3161, "alt_m": 540},
        "Guadalajara": {"lat": 20.6596, "lng": -103.3496, "alt_m": 1566}
    }
    city_names = list(cities.keys())
    
    if rank == 0:
        # ================= RANK 0: ROOT =================
        print("\n--- INICIANDO SISTEMA DE ANÁLISIS DE CALIDAD DEL AIRE ---")
        start_time = time.time()
        
        # 1. Ingesta
        print(f"\n[Rank 0] Fase 1: Ingesta concurrente (Asyncio) para {len(cities)} ciudades...")
        realtime_data = asyncio.run(ingest_realtime_data(cities))
        print(f"[Rank 0] Ingesta completada en {time.time() - start_time:.2f}s.")
        
        # 2. Distribución a trabajadores
        print("\n[Rank 0] Fase 2: Distribuyendo datos a procesos trabajadores (MPI)...")
        for i in range(1, 5):
            target_city = city_names[i-1]
            payload = {
                "city": target_city,
                "meta": cities[target_city],
                "data": realtime_data[target_city]
            }
            comm.send(payload, dest=i, tag=10)
            
        # 3. Aceleración GPU en el Root (mientras los workers procesan tiempo real)
        print("\n[Rank 0] Fase 3: Ejecutando modelo de correlación histórica masiva en GPU...")
        gpu_results = calculate_historical_correlation_gpu()
        print(f"[Rank 0] Resultados GPU: Correlación {gpu_results['correlacion_altitud_pm25']:.4f}, Anomalías {gpu_results['anomalias_detectadas']}")
        
        # 4. Recolectar resultados de los workers
        results = {}
        for i in range(1, 5):
            res = comm.recv(source=i, tag=20)
            results[res['city']] = res['summary']
            
        # 5. Generar output para el Dashboard
        print("\n[Rank 0] Fase 4: Consolidando datos para el Dashboard...")
        dashboard_data = {
            "gpu_analysis": gpu_results,
            "realtime_comparison": results
        }
        
        with open("dashboard_data.json", "w") as f:
            json.dump(dashboard_data, f, indent=4)
            
        print("\n=== PROCESAMIENTO COMPLETADO ===")
        print("Datos guardados en 'dashboard_data.json'. Ejecute el dashboard para visualizar.")
        
    elif rank <= 4:
        # ================= RANK 1-4: WORKERS =================
        # Fase 2: Limpieza y normalización distribuida
        payload = comm.recv(source=0, tag=10)
        city_name = payload["city"]
        meta = payload["meta"]
        data = payload["data"]
        
        # Usar Pandas para estructurar los datos
        df_flights = pd.DataFrame(data["air_traffic"])
        df_aq = pd.Series(data["air_quality"])
        
        # Lógica de negocio: Normalización
        # Ajustamos la altitud absoluta de los vuelos usando la elevación de la ciudad
        df_flights["relative_alt_m"] = df_flights["alt_m"] - meta["alt_m"]
        
        # Filtramos vuelos que vuelan por debajo de 3000 metros (más probables de afectar)
        low_flights = df_flights[df_flights["relative_alt_m"] < 3000]
        
        # Calcular el índice de riesgo basado en clima y densidad de vuelos bajos
        risk_index = (df_aq["pm25"] / 50) + (df_aq["pm10"] / 100) + (len(low_flights) * 0.1)
        
        summary = {
            "elevation_m": meta["alt_m"],
            "total_flights": len(df_flights),
            "low_altitude_flights": len(low_flights),
            "avg_flight_speed": float(df_flights["speed_kmh"].mean()),
            "pm25": float(df_aq["pm25"]),
            "pm10": float(df_aq["pm10"]),
            "o3": float(df_aq["o3"]),
            "environmental_risk_index": float(risk_index)
        }
        
        # Enviar resultados limpios de vuelta al Root
        comm.send({"city": city_name, "summary": summary}, dest=0, tag=20)

if __name__ == "__main__":
    main()
