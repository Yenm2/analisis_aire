import requests
import random
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

# Configuración
N_REQUESTS = 10
FILAS = 10000
COLUMNAS = 50

# --- TAREA 1: I/O Bound (API) ---
def fetch_simpson(id):
    url = f'https://thesimpsonsapi.com/api/characters/{id}'
    try:
        # Simulamos el request (el API puede ser lento o fallar)
        response = requests.get(url, timeout=5)
        return response.status_code
    except:
        return "Error"

# --- TAREA 2: CPU Bound (Matriz) ---
def generar_fila(n):
    # Cada proceso/hilo necesita su propia instancia de Random para evitar colisiones
    rd = random.Random()
    return [rd.randint(1, 9) for _ in range(COLUMNAS)]

def medir_rendimiento(tipo_executor, funcion, datos, nombre_prueba):
    inicio = time.time()
    with tipo_executor(max_workers=4) as executor:
        list(executor.map(funcion, datos))
    fin = time.time()
    print(f"  > {nombre_prueba}: {fin - inicio:.4f} segundos")

if __name__ == '__main__':
    ids = [random.randint(1, 100) for _ in range(N_REQUESTS)]
    indices = range(FILAS)

    print(f"--- COMPARATIVA: {N_REQUESTS} Requests (I/O Bound) ---")
    medir_rendimiento(ThreadPoolExecutor, fetch_simpson, ids, "Threads (Hilos)")
    medir_rendimiento(ProcessPoolExecutor, fetch_simpson, ids, "Processes (Procesos)")

    print(f"\n--- COMPARATIVA: Matriz {FILAS}x{COLUMNAS} (CPU Bound) ---")
    medir_rendimiento(ThreadPoolExecutor, generar_fila, indices, "Threads (Hilos)")
    medir_rendimiento(ProcessPoolExecutor, generar_fila, indices, "Processes (Procesos)")