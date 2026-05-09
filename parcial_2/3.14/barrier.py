import asyncio

barrier = asyncio.Barrier(3)

async def tarea(n):
    print(f"Tarea {n} esperando")
    await barrier.wait()
    print(f"Tarea {n} continúa")

async def main():
    await asyncio.gather(*(tarea(i) for i in range(3)))

asyncio.run(main())