import threading
import time

# Limita estrictamente a 2 accesos simultáneos
semaforo = threading.BoundedSemaphore(2)

def acceder_recurso(id_hilo):
    print(f"[Hilo {id_hilo}] Esperando acceso al recurso...")
    with semaforo:
        print(f">>> [Hilo {id_hilo}] Entró (Máximo 2 simultáneos). Procesando...")
        time.sleep(2)
        print(f"<<< [Hilo {id_hilo}] Terminó y liberó su lugar.")

hilos = [threading.Thread(target=acceder_recurso, args=(i,)) for i in range(4)]
for h in hilos: h.start()
for h in hilos: h.join()