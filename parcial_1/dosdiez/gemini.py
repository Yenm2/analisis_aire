import threading
import time
import random

def multiply_row(row_idx, A, B, result, N):
    """Calcula una fila completa de la matriz resultante."""
    for j in range(N):
        total = 0
        for k in range(N):
            total += A[row_idx][k] * B[k][j]
        result[row_idx][j] = total

def run_threaded_matrix_mult(N, num_threads):
    A = [[random.random() for _ in range(N)] for _ in range(N)]
    B = [[random.random() for _ in range(N)] for _ in range(N)]
    result = [[0 for _ in range(N)] for _ in range(N)]
    
    threads = []
    start_time = time.time()
    
    # Creación de hilos (división por filas)
    for i in range(N):
        t = threading.Thread(target=multiply_row, args=(i, A, B, result, N))
        threads.append(t)
        t.start()
        
        # Limitar hilos activos para no saturar el sistema
        if len(threads) >= num_threads:
            for thread in threads:
                thread.join()
            threads = []

    for t in threads:
        t.join()
        
    return time.time() - start_time

# Prueba de carga
n_size = 200 # NxN
exec_time = run_threaded_matrix_mult(n_size, 4)
print(f"Tiempo de ejecución para N={n_size}: {exec_time:.4f} segundos")