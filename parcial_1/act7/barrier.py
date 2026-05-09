import threading
import queue
import time

cola_tareas = queue.Queue(maxsize=5)

def productor():
    for i in range(1, 4):
        print(f"[Productor] Empaquetando y enviando Tarea-{i} a la cola...")
        cola_tareas.put(f"Tarea-{i}")
        time.sleep(1)

def consumidor():
    while True:
        try:
            # Si la cola está vacía por 3 segundos, asume que el trabajo terminó y sale del ciclo
            item = cola_tareas.get(timeout=3)
            print(f"   ---> [Consumidor] Recibió y ejecutó {item}")
            cola_tareas.task_done()
        except queue.Empty:
            print("   ---> [Consumidor] No hay más tareas entrantes. Apagando worker.")
            break

threading.Thread(target=productor).start()
threading.Thread(target=consumidor).start()