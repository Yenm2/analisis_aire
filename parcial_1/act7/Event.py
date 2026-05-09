import threading
import time

evento_db = threading.Event()

def worker_procesamiento():
    print("[Worker] Esperando inicialización de la base de datos...")
    evento_db.wait() # El hilo se duerme aquí
    print("[Worker] Señal recibida! Procesando transacciones.")

def inicializar_sistema():
    print("[Sistema] Levantando base de datos (tomará 3 segundos)...")
    time.sleep(3)
    print("[Sistema] Base de datos lista. Enviando señal al Worker.")
    evento_db.set() # Despierta al worker

threading.Thread(target=worker_procesamiento).start()
threading.Thread(target=inicializar_sistema).start()