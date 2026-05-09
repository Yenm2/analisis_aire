import threading
import random
import time

FILAS = 1500
COLUMNAS = 2000
THREADS = 4

matriz = [[0]*COLUMNAS for _ in range(FILAS)]

def llenar_matriz(inicio, fin):
    for i in range(inicio, fin):
        for j in range(COLUMNAS):
            matriz[i][j] = random.randint(1, 100)

inicio_tiempo = time.time()

hilos = []
bloque = FILAS // THREADS

for i in range(THREADS):
    inicio = i * bloque
    fin = FILAS if i == THREADS - 1 else (i + 1) * bloque
    hilo = threading.Thread(target=llenar_matriz, args=(inicio, fin))
    hilos.append(hilo)
    hilo.start()

for hilo in hilos:
    hilo.join()

fin_tiempo = time.time()

print("Tiempo:", fin_tiempo - inicio_tiempo)