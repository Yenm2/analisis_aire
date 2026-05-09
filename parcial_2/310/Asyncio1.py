import os
import re
from concurrent.futures import ThreadPoolExecutor

def contar_palabra_en_archivo(ruta, palabra):
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            texto = f.read().lower()

            # 🔥 conteo correcto con regex (palabras completas)
            conteo = len(re.findall(rf'\b{re.escape(palabra.lower())}\b', texto))

    except Exception as e:
        return (ruta, 0, str(e))
    
    return (ruta, conteo, None)


def buscar_en_archivos(directorio, palabra):
    if not os.path.exists(directorio):
        raise FileNotFoundError(f"No existe el directorio: {directorio}")

    archivos = [
        os.path.join(directorio, f)
        for f in os.listdir(directorio)
        if f.endswith(".txt")
    ]

    if not archivos:
        print("⚠️ No se encontraron archivos .txt en la carpeta")
        return []

    resultados = []

    with ThreadPoolExecutor() as executor:
        futures = [
            executor.submit(contar_palabra_en_archivo, archivo, palabra)
            for archivo in archivos
        ]

        for future in futures:
            resultados.append(future.result())

    return resultados


def generar_reporte(resultados):
    print("\n--- REPORTE FINAL ---")
    total = 0

    resultados = sorted(resultados, key=lambda x: x[1], reverse=True)

    for archivo, conteo, error in resultados:
        nombre = os.path.basename(archivo)

        if error:
            print(f"{nombre}: ERROR -> {error}")
        elif conteo > 0:
            print(f"{nombre}: {conteo} ocurrencias")
            total += conteo

    print(f"\nTOTAL: {total} ocurrencias")

base_dir = os.path.dirname(os.path.abspath(__file__))
directorio = os.path.join(base_dir, "archivos")

print("Buscando en:", directorio)
print("Existe:", os.path.exists(directorio))

palabra = "el"

resultados = buscar_en_archivos(directorio, palabra)
generar_reporte(resultados)