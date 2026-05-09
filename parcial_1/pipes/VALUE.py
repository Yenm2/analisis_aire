from multiprocessing import Process, Value, Lock

def contador(n, lock):
    for _ in range(100):
        with lock: # SIN ESTO EL CÓDIGO NO SIRVE EN PRODUCCIÓN
            n.value += 1

if __name__ == '__main__':
    num = Value('i', 0) # 'i' es para entero
    lock = Lock()
    procesos = [Process(target=contador, args=(num, lock)) for _ in range(10)]
    
    for p in procesos: p.start()
    for p in procesos: p.join()
    
    print(f"Valor final: {num.value}") # Debe ser 1000