# Differential test for code.replace(), @types.coroutine, CO_ITERABLE_COROUTINE, and awaiting generator coroutines
import types


@types.coroutine
def yield_step(val: int):
    got = yield val
    return got + 1


async def driver() -> int:
    a = await yield_step(10)
    b = await yield_step(20)
    return a + b


def run_coro(c) -> tuple[list[int], int]:
    yielded: list[int] = []
    send_val = None
    while True:
        try:
            y = c.send(send_val)
            yielded.append(y)
            send_val = y * 2
        except StopIteration as e:
            return yielded, e.value


print("flags_set:", bool(yield_step.__code__.co_flags & 0x100))
g = yield_step(5)
print("gen_flags:", bool(g.gi_code.co_flags & 0x100))
g.close()

co2 = yield_step.__code__.replace(co_name="renamed_step")
print("code_replace:", co2.co_name, yield_step.__code__.co_name)

print("driven:", run_coro(driver()))
