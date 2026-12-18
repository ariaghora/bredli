# Differential test: async def, await, async for, async with, async generators,
# async comprehensions, and compiled <-> exec coroutine interop.
import types

async def compiled_coro(x):
    return x * 10

ns = {"compiled_coro": compiled_coro}
exec("""
class YieldVal:
    def __init__(self, v):
        self.v = v
    def __await__(self):
        got = yield self.v
        return got

class AsyncRange:
    def __init__(self, n):
        self.i = 0
        self.n = n
    def __aiter__(self):
        return self
    async def __anext__(self):
        if self.i >= self.n:
            raise StopAsyncIteration
        v = self.i
        self.i += 1
        x = await YieldVal(f'item:{v}')
        return v + x

class AsyncCM:
    def __init__(self, log, suppress=False):
        self.log = log
        self.suppress = suppress
    async def __aenter__(self):
        v = await YieldVal('aenter')
        self.log.append(f'entered:{v}')
        return v
    async def __aexit__(self, tp, val, tb):
        v = await YieldVal('aexit')
        self.log.append(('aexit', tp.__name__ if tp else None, v))
        return self.suppress

async def agen(n):
    for i in range(n):
        x = await YieldVal(f'ag:{i}')
        yield i * 10 + x

async def main_coro(log):
    total = 0
    async with AsyncCM(log) as e:
        total += e
        async for item in AsyncRange(3):
            total += item
    async with AsyncCM(log, suppress=True):
        log.append('will_raise')
        raise RuntimeError('boom')
    comp_res = [x async for x in agen(3) if x > 5]
    return (total, comp_res, f'sum={total + await YieldVal("final")}')

async def exec_calls_compiled(x):
    a = await compiled_coro(x)
    return a + 5
""", ns)

def drive(coro, replies):
    it = iter(replies)
    yielded = []
    arg = None
    try:
        while True:
            y = coro.send(arg)
            yielded.append(y)
            arg = next(it)
    except StopIteration as e:
        return yielded, e.value

alog = []
coro = ns["main_coro"](alog)
print("coro_type:", isinstance(coro, types.CoroutineType))
ys, rv = drive(coro, [100, 10, 20, 30, 1, 200, 2, 1, 2, 3, 5])
print("coro_yielded:", ys)
print("coro_ret:", rv)
print("coro_log:", alog)

# Compiled async def awaiting exec-defined async def awaiting compiled async def
async def compiled_caller():
    r = await ns["exec_calls_compiled"](7)
    return r + 1

c2 = compiled_caller()
try:
    c2.send(None)
except StopIteration as e:
    print("cross_coro:", e.value)

# Async syntax errors
for label, src, mode in [
    ("await_top", "await x", "eval"),
    ("await_sync", "def f():\n    await x\n", "exec"),
    ("afor_sync", "def f():\n    async for x in a:\n        pass\n", "exec"),
    ("awith_sync", "def f():\n    async with a:\n        pass\n", "exec"),
    ("yf_async", "async def f():\n    yield from a\n", "exec"),
    ("ret_agen", "async def f():\n    yield 1\n    return 2\n", "exec"),
]:
    try:
        compile(src, "<a>", mode)
        print("UNEXPECTED_OK:", label)
    except SyntaxError:
        print("SyntaxError OK:", label)
