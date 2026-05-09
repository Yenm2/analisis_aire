import threading
import random
import time

class CuentaBancaria:
    def __init__(self, id_cuenta, saldo):
        self.id = id_cuenta
        self.saldo = saldo
        self.lock = threading.Lock()

    def depositar(self, cantidad):
        self.saldo += cantidad

    def retirar(self, cantidad):
        if cantidad <= 0:
            return False

        if self.saldo >= cantidad:
            self.saldo -= cantidad
            return True
        return False


def transferir(origen, destino, cantidad):

    if origen.id == destino.id:
        return

    if cantidad <= 0:
        return

    primera, segunda = sorted([origen, destino], key=lambda x: x.id)

    with primera.lock:
        with segunda.lock:
            try:
                if origen.retirar(cantidad):
                    destino.depositar(cantidad)
                    print(f"Transferencia: {cantidad} de {origen.id} -> {destino.id}")
                else:
                    print(f"Fondos insuficientes en cuenta {origen.id}")
            except Exception as e:
                print(f"Error en transferencia: {e}")


def tarea_transferencia(cuentas, repeticiones=10):
    for _ in range(repeticiones):
        origen, destino = random.sample(cuentas, 2)
        cantidad = random.randint(1, 100)

        transferir(origen, destino, cantidad)
        time.sleep(0.05)

NUM_CUENTAS = 5
SALDO_INICIAL = 1000
NUM_THREADS = 5

cuentas = [CuentaBancaria(i, SALDO_INICIAL) for i in range(NUM_CUENTAS)]

total_inicial = sum(c.saldo for c in cuentas)


threads = []
for _ in range(NUM_THREADS):
    t = threading.Thread(target=tarea_transferencia, args=(cuentas,))
    threads.append(t)
    t.start()

for t in threads:
    t.join()

print("\n--- SALDOS FINALES ---")
total_final = 0

for c in cuentas:
    print(f"Cuenta {c.id}: {c.saldo}")
    total_final += c.saldo

print(f"\nTOTAL INICIAL: {total_inicial}")
print(f"TOTAL FINAL:   {total_final}")

if total_inicial != total_final:
    print("ERROR: inconsistencia detectada (se perdió o duplicó dinero)")
else:
    print("Sistema consistente (sin pérdida de dinero)")