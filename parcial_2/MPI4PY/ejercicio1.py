from mpi4py import MPI
import numpy as np
import time
import sys

def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    N = 10000 
    M = 1000
    
    if N % size != 0:
        if rank == 0:
            print(f"Error: N ({N}) debe ser divisible por el número de procesos ({size})")
        return

    rows_per_process = N // size

    local_matrix = np.random.randint(0, 100, size=(rows_per_process, M), dtype=np.int32)

    if rank == 0:
        print(f"--- Comparación de MPI4py: Serializable vs Buffers ---")
        print(f"Matriz total: {N}x{M} ({N*M} elementos)")
        print(f"Procesos: {size} ({rows_per_process} filas por proceso)\n")

    comm.Barrier()
    start_ser = time.time()
    
    data_ser = comm.gather(local_matrix, root=0)
    
    if rank == 0:
        full_matrix_ser = np.vstack(data_ser)
    
    comm.Barrier()
    end_ser = time.time()
    time_ser = end_ser - start_ser

    full_matrix_buf = None
    if rank == 0:
        full_matrix_buf = np.empty((N, M), dtype=np.int32)

    comm.Barrier()
    start_buf = time.time()

    comm.Gather(local_matrix, full_matrix_buf, root=0)
    
    comm.Barrier()
    end_buf = time.time()
    time_buf = end_buf - start_buf

    # Resultados (Solo en Rank 0)
    if rank == 0:
        print(f"{'Metodo':<25} | {'Tiempo (segundos)':<20}")
        print("-" * 50)
        print(f"{'Serializable (gather)':<25} | {time_ser:<20.6f}")
        print(f"{'Buffers/Arrays (Gather)':<25} | {time_buf:<20.6f}")
        

if __name__ == "__main__":
    main()
