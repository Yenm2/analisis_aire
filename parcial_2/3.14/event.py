import asyncio

cond = asyncio.Condition()
dato = None

async def consumidor():
    global dato
    async with cond:
        await cond.wait()
        print("Dato recibido:", dato)

async def productor():
    global dato
    await asyncio.sleep(1)
    async with cond:
        dato = "Listo"
        cond.notify_all()

async def main():
    await asyncio.gather(consumidor(), productor())

asyncio.run(main())