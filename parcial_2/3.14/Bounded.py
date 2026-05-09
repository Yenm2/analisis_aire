import asyncio

sem = asyncio.BoundedSemaphore(2)

async def tarea():
    async with sem:
        print("Usando recurso")
        await asyncio.sleep(1)

async def main():
    await asyncio.gather(tarea(), tarea(), tarea())

asyncio.run(main())