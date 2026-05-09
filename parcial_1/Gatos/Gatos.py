import threading
import time
import random

# Configuración
N = 400  # Tamaño de la matriz (NxN)
NUM_THREADS = 4  # Número de hilos a utilizar

def multiply_row(row_index, matrix_a, matrix_b, result):
    """Calcula una fila completa de la matriz resultante."""
    size = len(matrix_b)
    for j in range(size):
        total = 0
        for k in range(size):
            total += matrix_a[row_index][k] * matrix_b[k][j]
        result[row_index][j] = total

def threaded_matrix_multiplication(matrix_a, matrix_b, num_threads):
    size = len(matrix_a)
    result = [[0 for _ in range(size)] for _ in range(size)]
    threads = []

    # Dividimos las filas entre los hilos disponibles
    for i in range(size):
        t = threading.Thread(target=multiply_row, args=(i, matrix_a, matrix_b, result))
        threads.append(t)
        t.start()

        # Limitamos la cantidad de hilos activos para no saturar el sistema
        if len(threads) >= num_threads:
            for t in threads:
                t.join()
            threads = []

    # Asegurar que los últimos hilos terminen
    for t in threads:
        t.join()
        
    return result

# 1. Generar matrices aleatorias
A = [[random.random() for _ in range(N)] for _ in range(N)]
B = [[random.random() for _ in range(N)] for _ in range(N)]

# 2. Medir tiempo
print(f"Iniciando multiplicación {N}x{N} con {NUM_THREADS} hilos...")
start_time = time.time()
resultado = threaded_matrix_multiplication(A, B, NUM_THREADS)
end_time = time.time()

print(f"--- Tiempo total: {end_time - start_time:.4f} segundos ---")