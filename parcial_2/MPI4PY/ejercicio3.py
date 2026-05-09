from mpi4py import MPI
import numpy as np
import time

def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    M, N, P = 800, 800, 800 

    r = int(np.sqrt(size))
    while size % r != 0:
        r -= 1
    c = size // r

    rows_per_block = M // r
    cols_per_block = P // c

    if rank == 0:
        print(f"Proc: {size} (Grid {r}x{c}) | Mat: {M}x{N} x {N}x{P}")

        if M % r != 0 or P % c != 0:
            print(f"Error: Dimensiones no divisibles.")
            comm.Abort()
        
        A = np.random.uniform(1, 10, (M, N)).astype(np.float64)
        B = np.random.uniform(1, 10, (N, P)).astype(np.float64)
        
        start_time = time.time()
        
        for dest in range(size):
            i_grid = dest // c
            j_grid = dest % c
            
            a_strip = A[i_grid * rows_per_block : (i_grid + 1) * rows_per_block, :]
            b_strip = B[:, j_grid * cols_per_block : (j_grid + 1) * cols_per_block]
            
            if dest == 0:
                local_A = a_strip
                local_B = b_strip
            else:
                comm.send(a_strip, dest=dest, tag=11)
                comm.send(b_strip, dest=dest, tag=12)
    else:
        local_A = comm.recv(source=0, tag=11)
        local_B = comm.recv(source=0, tag=12)

    local_C = np.matmul(local_A, local_B)

    if rank == 0:
        C_final = np.empty((M, P), dtype=np.float64)
        C_final[0:rows_per_block, 0:cols_per_block] = local_C
        
        for src in range(1, size):
            i_grid = src // c
            j_grid = src % c
            remote_C_block = comm.recv(source=src, tag=13)
            r_start, r_end = i_grid * rows_per_block, (i_grid + 1) * rows_per_block
            c_start, c_end = j_grid * cols_per_block, (j_grid + 1) * cols_per_block
            C_final[r_start:r_end, c_start:c_end] = remote_C_block
            
        end_time = time.time()
        
        print(f"Tiempo: {end_time - start_time:.6f} s")
        
        expected_C = np.matmul(A, B)
        if np.allclose(C_final, expected_C, atol=1e-8):
            print("Resultado: OK")
        else:
            print("Resultado: ERROR")
        
    else:
        comm.send(local_C, dest=0, tag=13)

if __name__ == "__main__":
    main()
