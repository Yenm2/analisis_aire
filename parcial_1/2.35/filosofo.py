import threading
import time
import random

class Filosofo(threading.Thread):
    def __init__(self, id_filosofo, id_izq, tenedor_izq, id_der, tenedor_der):
        super().__init__()
        self.id = id_filosofo
        
        # Corrección: Comparamos los IDs enteros de los recursos para imponer la jerarquía.
        # El tenedor con el número más bajo siempre se bloquea primero.
        if id_izq < id_der:
            self.primer_tenedor = tenedor_izq
            self.segundo_tenedor = tenedor_der
        else:
            self.primer_tenedor = tenedor_der
            self.segundo_tenedor = tenedor_izq

    def run(self):
        for _ in range(2): # Comen 2 veces para la simulación
            print(f"Filósofo {self.id} está pensando...")
            time.sleep(random.uniform(0.1, 0.5))
            
            print(f"Filósofo {self.id} intentando tomar tenedores...")
            with self.primer_tenedor:
                with self.segundo_tenedor:
                    print(f"*** Filósofo {self.id} ESTÁ COMIENDO ***")
                    time.sleep(random.uniform(0.1, 0.5))
            print(f"Filósofo {self.id} terminó y soltó los tenedores.")

# Inicializamos 5 tenedores (Locks)
tenedores = [threading.Lock() for _ in range(5)]

# Creamos y lanzamos a los 5 filósofos
filosofos = []
for i in range(5):
    id_izq = i
    id_der = (i + 1) % 5
    
    t_izq = tenedores[id_izq]
    t_der = tenedores[id_der]
    
    # Pasamos tanto los IDs como los objetos Lock
    f = Filosofo(i, id_izq, t_izq, id_der, t_der)
    filosofos.append(f)
    f.start()

for f in filosofos:
    f.join()
    
print("Simulación terminada. Ningún hilo se bloqueó infinitamente.")