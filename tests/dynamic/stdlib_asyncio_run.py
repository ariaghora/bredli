# Differential test for asyncio.run with @types.coroutine, code.replace, sleep(0), gather, Queue, and Event
import asyncio
import types


@types.coroutine
def yield_once():
    yield


async def run_async() -> tuple[list[int], int, bool]:
    ev = asyncio.Event()
    q: asyncio.Queue[int] = asyncio.Queue()

    async def producer() -> int:
        await asyncio.sleep(0)
        await yield_once()
        await q.put(10)
        await q.put(20)
        ev.set()
        return 30

    async def consumer() -> list[int]:
        await ev.wait()
        a = await q.get()
        b = await q.get()
        return [a, b]

    items, ret = await asyncio.gather(consumer(), producer())
    return items, ret, ev.is_set()


print("asyncio:", asyncio.run(run_async()))
