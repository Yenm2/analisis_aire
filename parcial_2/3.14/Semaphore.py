import asyncio

sem = asyncio.Semaphore(2)

async def tarea(n):
    async with sem:
        print(f"Tarea {n} ejecutándose")
        await asyncio.sleep(2)

async def main():
    await asyncio.gather(*(tarea(i) for i in range(5)))

asyncio.run(main())