import threading
import time
import random

SILLAS_TOTALES = 3
sillas_libres = SILLAS_TOTALES
lock_sillas = threading.Lock()


clientes_esperando = threading.Semaphore(0)
barbero_listo = threading.Semaphore(0)

def barbero():
    while True:
        print("[Barbero] Durmiendo... esperando clientes.")
        
        clientes_esperando.acquire()
        
        with lock_sillas:
            global sillas_libres
            sillas_libres += 1 
            print(f"[Barbero] Cliente pasó al corte. Sillas de espera libres: {sillas_libres}")
            
        barbero_listo.release() 
        
        print("[Barbero] Cortando el pelo...")
        time.sleep(random.uniform(0.5, 1.0))
        print("[Barbero] Terminó el corte.")

def cliente(id_cliente):
    global sillas_libres
    time.sleep(random.uniform(0.1, 2.0)) 
    
    with lock_sillas:
        if sillas_libres > 0:
            sillas_libres -= 1
            print(f"[Cliente {id_cliente}] Entró a sala de espera. Sillas libres: {sillas_libres}")
            clientes_esperando.release() 
            esperar = True
        else:
            print(f">>> ALERTA: [Cliente {id_cliente}] Sala llena. El cliente se fue frustrado (Load Shedding).")
            esperar = False
            
    if esperar:
        barbero_listo.acquire() 
        print(f"[Cliente {id_cliente}] Le están cortando el pelo.")

hilo_barbero = threading.Thread(target=barbero, daemon=True)
hilo_barbero.start()

hilos_clientes = [threading.Thread(target=cliente, args=(i,)) for i in range(8)]
for c in hilos_clientes: c.start()
for c in hilos_clientes: c.join()

print("Simulación de barbería terminada.")