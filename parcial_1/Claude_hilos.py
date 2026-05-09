import threading
import time
import random

def claude_worker(A, B, result, rows, cols):
    for i in rows:
        for j in cols:
            result[i][j] = sum(A[i][k] * B[k][j] for k in range(len(B)))

def claude_solution(A, B, num_threads=4):
    n = len(A)
    result = [[0]*n for _ in range(n)]
    mid = n // 2
    row_chunks = [list(range(0, mid)), list(range(mid, n))]
    col_chunks = [list(range(0, mid)), list(range(mid, n))]
    combos = [(r, c) for r in row_chunks for c in col_chunks]
    threads = []
    for rows, cols in combos[:num_threads]:
        t = threading.Thread(target=claude_worker, args=(A, B, result, rows, cols))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    return result

def generate_matrix(n):
    return [[random.uniform(1, 10) for _ in range(n)] for _ in range(n)]

for N in [50, 100, 150, 200]:
    A = generate_matrix(N)
    B = generate_matrix(N)
    t1 = time.perf_counter()
    claude_solution(A, B)
    t = time.perf_counter() - t1
    print(f"Claude {N}x{N}: {t:.4f}s")