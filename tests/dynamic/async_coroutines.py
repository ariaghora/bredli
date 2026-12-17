class Tick:
    def __init__(self, n):
        self.n = n
    def __await__(self):
        for i in range(self.n):
            yield ('tick', i)
        return self.n * 10

async def leaf(x):
    got = await Tick(2)
    return x + got

async def top(k):
    a = await leaf(k)
    b = await leaf(a)
    return (a, b)

def run(coro):
    try:
        r = coro.send(None)
        while True:
            print('loop saw', r)
            r = coro.send(None)
    except StopIteration as e:
        return e.value

print(run(top(1)))
c = top(5)
print(type(c).__name__)
c.close()

class CM:
    async def __aenter__(self):
        print('aenter')
        return 'v'
    async def __aexit__(self, et, ev, tb):
        print('aexit', et.__name__ if et else None)
        return False

async def use():
    async with CM() as v:
        print('body', v)
    try:
        async with CM():
            raise KeyError('x')
    except KeyError as e:
        print('caught', e)
    return 'done'
print(run(use()))

async def agen(n):
    for i in range(n):
        yield i
        await Tick(1)

async def consume():
    out = []
    async for v in agen(3):
        out.append(v)
    return out
print(run(consume()))

class AIt:
    def __init__(self):
        self.i = 0
    def __aiter__(self):
        return self
    async def __anext__(self):
        self.i += 1
        if self.i > 2:
            raise StopAsyncIteration
        return self.i
async def c2():
    r = []
    async for x in AIt():
        r.append(x)
    else:
        r.append('else')
    return r
print(run(c2()))

async def boom():
    raise ValueError('bad')
async def catcher():
    try:
        await boom()
    except ValueError as e:
        return 'got ' + str(e)
print(run(catcher()))
cc = boom()
try:
    cc.send(None)
except ValueError as e:
    print('direct', e)
try:
    for _ in top(1): pass
except TypeError as e:
    print(e)
z = top(3)
z.close()
print('closed')
