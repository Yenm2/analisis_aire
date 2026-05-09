import threading
import time

lock = threading.Lock()
recurso_compartido = 0

def actualizar_recurso_seguro(id_hilo):
    global recurso_compartido
    
    # En lugar de esperar infinitamente, intentamos adquirir el lock con un límite de tiempo.
    if lock.acquire(timeout=2.0):
        try:
            print(f"Hilo {id_hilo} adquirió el lock.")
            temp = recurso_compartido
            time.sleep(0.1)  # Simulando operación de I/O o base de datos
            recurso_compartido = temp + 1
        finally:
            # Garantiza la liberación incluso si ocurre una excepción catastrófica en el try
            lock.release() 
            print(f"Hilo {id_hilo} liberó el lock.")
    else:
        # Falla controlada: Evitamos el Deadlock y podemos alertar al sistema de monitoreo.
        print(f"ALERTA: Hilo {id_hilo} abortó. Posible cuello de botella o Deadlock detectado.")

hilos = [threading.Thread(target=actualizar_recurso_seguro, args=(i,)) for i in range(3)]
for h in hilos: h.start()
for h in hilos: h.join()