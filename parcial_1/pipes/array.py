from multiprocessing import Process, Array

def duplicar(arr):
    for i in range(len(arr)):
        arr[i] = arr[i] * 2

if __name__ == '__main__':
    # 'd' para double, inicializado con valores
    shared_array = Array('d', [1.1, 2.2, 3.3])
    
    p = Process(target=duplicar, args=(shared_array,))
    p.start()
    p.join()
    
    print(f"Array modificado: {shared_array[:]}")