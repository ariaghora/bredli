# Coroutine/generator frame slot C11 codegen with inline conditional str/int/val across yield/await.
def gen_cond(fd: int):
    label = "stdout" if fd == 1 else "stderr"
    yield label
    other = "err" if fd != 1 else "out"
    yield (label, other)

print(list(gen_cond(1)))
print(list(gen_cond(2)))

async def coro_cond(fd: int):
    async def helper():
        return "stdout" if fd == 1 else "stderr"
    a = "stdout" if fd == 1 else "stderr"
    b = await helper()
    return a, b

def drive(c):
    try:
        c.send(None)
    except StopIteration as e:
        return e.value

print(drive(coro_cond(1)))
print(drive(coro_cond(2)))
