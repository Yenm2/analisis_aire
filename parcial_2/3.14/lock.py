import asyncio

lock = asyncio.Lock()
contador = 0

async def tarea():
    global contador
    async with lock:
        temp = contador
        await asyncio.sleep(1)
        contador = temp + 1

async def main():
    await asyncio.gather(tarea(), tarea(), tarea())
    print(contador)

asyncio.run(main())