from multiprocessing import Process, Pipe

def responder(conn):
    msg = conn.recv()
    print(f"[Hijo] Mensaje recibido: {msg}")
    conn.send("Respuesta desde el Pipe")
    conn.close()

if __name__ == '__main__':
    padre_conn, hijo_conn = Pipe()
    p = Process(target=responder, args=(hijo_conn,))
    p.start()
    
    padre_conn.send("Hola Hijo")
    print(f"[Padre] El hijo dijo: {padre_conn.recv()}")
    p.join()