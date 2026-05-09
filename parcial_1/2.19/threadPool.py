import threading
import time
import random
from concurrent.futures import ThreadPoolExecutor

# Configuración de la matriz
N, M = 100, 100

def llenar_celda(matriz, i, j):
    """Simula una carga de trabajo asignando un valor aleatorio."""
    matriz[i][j] = random.randint(1, 100)

def ejecucion_manual(n, m):
    matriz = [[0]*m for _ in range(n)]
    threads = []
    start_time = time.time()
    
    for i in range(n):
        for j in range(m):
            t = threading.Thread(target=llenar_celda, args=(matriz, i, j))
            threads.append(t)
            t.start()
            
    for t in threads:
        t.join()
        
    return time.time() - start_time

def ejecucion_pool(n, m, max_workers=10):
    matriz = [[0]*m for _ in range(n)]
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        for i in range(n):
            for j in range(m):
                executor.submit(llenar_celda, matriz, i, j)
                
    return time.time() - start_time

# Prueba de rendimiento
t_manual = ejecucion_manual(N, M)
t_pool = ejecucion_pool(N, M)

print(f"Resultado Manual: {t_manual:.4f}s")
print(f"Resultado Pool: {t_pool:.4f}s")