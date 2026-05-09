import asyncio
import aiohttp
import aiofiles
import random
import time
import os

# 1. Aislamiento de Tarea CPU-Bound
def calcular_matriz_cpu(n: int, m: int) -> int:
    """Genera la matriz de forma aislada para no bloquear operaciones de I/O."""
    matriz = [[random.randint(1, 100) for _ in range(m)] for _ in range(n)]
    return sum(sum(fila) for fila in matriz)

async def tarea_matriz(n: int, m: int) -> int:
    print(f"[MATRIZ] Procesando en hilo dedicado ({n}x{m})...")
    resultado = await asyncio.to_thread(calcular_matriz_cpu, n, m)
    print("[MATRIZ] Cálculo finalizado.")
    return resultado

# 2. Peticiones de Red (I/O-Bound) con Tolerancia a Fallos
async def obtener_pokemon(session: aiohttp.ClientSession) -> str:
    pokemon_id = random.randint(1, 151)
    url = f"https://pokeapi.co/api/v2/pokemon/{pokemon_id}"
    print(f"[API] Solicitando PokeAPI (ID: {pokemon_id})...")
    
    try:
        # El timeout previene que una red lenta congele el event loop
        async with session.get(url, timeout=10) as response:
            response.raise_for_status()
            data = await response.json()
            return data['sprites']['front_default']
    except Exception as e:
        print(f"[ERROR CRÍTICO] Fallo en PokeAPI: {e}")
        return None

async def obtener_simpsons(session: aiohttp.ClientSession) -> str:
    char_id = random.randint(1, 50)
    url = f"https://thesimpsonsapi.com/api/characters/{char_id}"
    print(f"[API] Solicitando The Simpsons API (ID: {char_id})...")
    
    try:
        async with session.get(url, timeout=10) as response:
            response.raise_for_status()
            data = await response.json(content_type=None)
            nombre = data.get('name', 'Desconocido')
            frases = data.get('phrases', [])
            frase = random.choice(frases) if frases else 'Sin frases disponibles'
            return f"{nombre}: \"{frase}\""
    except Exception as e:
        print(f"[ERROR CRÍTICO] Fallo en The Simpsons API: {e}")
        return None

# 3. Descarga Segura con Chunking (I/O-Bound)
async def descargar_imagen(session: aiohttp.ClientSession, url: str, nombre_archivo: str):
    if not url:
        print(f"[SKIP] Omitiendo {nombre_archivo} por fallo previo en la obtención de URL.")
        return

    print(f"[DOWNLOAD] Descargando {nombre_archivo}...")
    try:
        async with session.get(url, timeout=15) as response:
            response.raise_for_status()
            async with aiofiles.open(nombre_archivo, mode='wb') as f:
                # Escribir en fragmentos (chunks) de 64KB protege la memoria RAM.
                # NUNCA uses response.read() completo para descargar archivos.
                async for chunk in response.content.iter_chunked(65536):
                    await f.write(chunk)
        print(f"[DOWNLOAD] {nombre_archivo} guardado exitosamente.")
    except Exception as e:
        print(f"[ERROR] Fallo al descargar y guardar {nombre_archivo}: {e}")

async def main():
    tiempo_inicio = time.perf_counter()
    N, M = 2000, 2000

    # Desplegar tarea intensiva en CPU
    task_matriz = asyncio.create_task(tarea_matriz(N, M))

    # Ejecutar peticiones de red usando un único ClientSession
    async with aiohttp.ClientSession() as session:
        poke_url, simpsons_quote = await asyncio.gather(
            obtener_pokemon(session),
            obtener_simpsons(session)
        )

        # Iniciar descargas solo si las URLs fueron resueltas
        await asyncio.gather(
            descargar_imagen(session, poke_url, 'pokemon.png')
        )

    # Sincronizar y obtener el resultado de la operación matemática
    suma_matriz = await task_matriz
    
    print(f"\n[RESULTADO] Suma de la matriz: {suma_matriz}")
    print(f"[RESULTADO] Simpsons (Quote): {simpsons_quote}")
    print(f"[PERFORMANCE] Ejecución finalizada en: {time.perf_counter() - tiempo_inicio:.2f} segundos")

if __name__ == "__main__":
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())