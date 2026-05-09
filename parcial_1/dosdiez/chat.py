import threading
import random
import time

def multiply_row(A, B, result, row):
    n = len(B)
    for j in range(n):
        result[row][j] = sum(A[row][k] * B[k][j] for k in range(n))

def threaded_matrix_multiplication(A, B):
    n = len(A)
    result = [[0]*n for _ in range(n)]
    threads = []

    for i in range(n):
        t = threading.Thread(target=multiply_row, args=(A, B, result, i))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    return result

# Prueba de rendimiento
N = 300
A = [[random.random() for _ in range(N)] for _ in range(N)]
B = [[random.random() for _ in range(N)] for _ in range(N)]

start = time.time()
threaded_matrix_multiplication(A, B)
end = time.time()

print(f"Tiempo de ejecución: {end - start:.2f} segundos")
