from multiprocessing import Process, Manager

def llenar_lista(lista_compartida, dict_compartido):
    lista_compartida.append("Elemento nuevo")
    dict_compartido["id"] = 123
    dict_compartido["status"] = "Activo"

if __name__ == '__main__':
    with Manager() as manager:
        L = manager.list()
        D = manager.dict()
        
        p = Process(target=llenar_lista, args=(L, D))
        p.start()
        p.join()
        
        print(f"Lista: {L}")
        print(f"Diccionario: {D}")