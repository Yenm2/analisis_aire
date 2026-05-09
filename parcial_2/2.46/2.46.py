import numpy as np
import numba as nb
import time

N_eq = 10_000_000
N_mat = 1000

print(f"--- Resolviendo la ecuación y = 3x² + 2x + 1 (N={N_eq:,}) ---")

x_np = np.random.rand(N_eq)
start_time = time.time()
y_np = 3 * x_np**2 + 2 * x_np + 1
time_np_eq = time.time() - start_time
print(f"NumPy tiempo: {time_np_eq:.5f} segundos")


@nb.njit
def ecuacion_numba(x):
    return 3 * x**2 + 2 * x + 1

_ = ecuacion_numba(x_np[:10])

start_time = time.time()
y_nb = ecuacion_numba(x_np)
time_nb_eq = time.time() - start_time
print(f"Numba tiempo: {time_nb_eq:.5f} segundos")

print(f"\n--- Multiplicación de Matrices ({N_mat}x{N_mat}) ---")

A_np = np.random.rand(N_mat, N_mat)
B_np = np.random.rand(N_mat, N_mat)

start_time = time.time()
C_np = np.dot(A_np, B_np)
time_np_mat = time.time() - start_time
print(f"NumPy tiempo: {time_np_mat:.5f} segundos")


@nb.njit(parallel=True)
def mult_matrices_numba(A, B):
    m, n = A.shape
    _, p = B.shape
    C = np.zeros((m, p))
    for i in nb.prange(m):
        for j in range(p):
            for k in range(n):
                C[i, j] += A[i, k] * B[k, j]
    return C

_ = mult_matrices_numba(A_np[:10, :10], B_np[:10, :10])

start_time = time.time()
C_nb = mult_matrices_numba(A_np, B_np)
time_nb_mat = time.time() - start_time
print(f"Numba tiempo: {time_nb_mat:.5f} segundos")
