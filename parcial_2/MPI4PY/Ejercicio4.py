from mpi4py import MPI
import time

def is_prime(n):
    if n < 2: return False
    if n == 2: return True
    if n % 2 == 0: return False
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0: return False
    return True

def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    M, N = 1, 100000

    total_numbers = N - M + 1
    segment_size = total_numbers // size
    local_start = M + rank * segment_size
    local_end = M + (rank + 1) * segment_size - 1
    
    if rank == size - 1:
        local_end = N

    if rank == 0:
        start_time = time.time()

    local_primes = [n for n in range(local_start, local_end + 1) if is_prime(n)]
    all_primes_list = comm.gather(local_primes, root=0)

    if rank == 0:
        final_primes = [p for sub in all_primes_list for p in sub]
        end_time = time.time()
        
        print(f"Rango: [{M}, {N}] | Proc: {size}")
        print(f"Primos encontrados: {len(final_primes)}")
        print(f"Tiempo: {end_time - start_time:.6f} s")

if __name__ == "__main__":
    main()
