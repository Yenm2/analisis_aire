from mpi4py import MPI
import numpy as np
import time
import sys

sys.setrecursionlimit(20000)

def merge(left, right):
    result = np.empty(len(left) + len(right), dtype=np.int32)
    i = j = k = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result[k] = left[i]
            i += 1
        else:
            result[k] = right[j]
            j += 1
        k += 1
    if i < len(left):
        result[k:] = left[i:]
    if j < len(right):
        result[k:] = right[j:]
    return result

def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)

def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()
    N = 20000 
    if rank == 0:
        if N % size != 0:
            print(f"Error: N ({N}) debe ser divisible por el número de procesos ({size}).")
            comm.Abort()
        data = np.random.randint(0, 100000, size=N, dtype=np.int32)
        print(f"[Proceso {rank}] Generando lista de {N} elementos...")
    else:
        data = None
    n_local = N // size
    local_data = np.empty(n_local, dtype=np.int32)
    comm.Scatter(data, local_data, root=0)
    print(f"[Proceso {rank}] Ordenando segmento local de {n_local} elementos...")
    start_time = time.time()
    local_sorted = merge_sort(local_data)
    step = 1
    while step < size:
        if rank % (2 * step) == 0:
            if rank + step < size:
                received_data = comm.recv(source=rank + step)
                local_sorted = merge(local_sorted, received_data)
        elif rank % step == 0:
            dest = rank - step
            comm.send(local_sorted, dest=dest)
            break
        step *= 2
    if rank == 0:
        end_time = time.time()
        print("\n" + "="*40, flush=True)
        print("RESULTADOS DEL MERGE SORT PARALELO", flush=True)
        print("="*40, flush=True)
        print(f"Total de elementos: {N}", flush=True)
        print(f"Número de procesos: {size}", flush=True)
        print(f"Tiempo total de ejecución: {end_time - start_time:.6f} segundos", flush=True)
        is_sorted = np.all(local_sorted[:-1] <= local_sorted[1:])
        print("="*40, flush=True)

if __name__ == "__main__":
    main()
