class CM:
    def __init__(self, name, swallow=False):
        self.name = name
        self.swallow = swallow
    def __enter__(self):
        print('enter', self.name)
        return self.name.upper()
    def __exit__(self, et, ev, tb):
        print('exit', self.name, et.__name__ if et else None, ev)
        return self.swallow

with CM('a') as x:
    print('body', x)
with CM('b') as x, CM('c') as y:
    print(x, y)
with (CM('d') as p, CM('e') as q,):
    print(p, q)
with CM('s', True):
    raise ValueError('hidden')
print('after swallow')
try:
    with CM('t'):
        raise KeyError('k')
except KeyError as e:
    print('got', e)

def f():
    with CM('r'):
        return 5
print(f())
for i in range(3):
    with CM('loop%d' % i):
        if i == 1:
            continue
        if i == 2:
            break
        print('i', i)

def g():
    with CM('gen') as v:
        yield v
        yield 2
gg = g()
print(next(gg))
gg.close()
print(list(g()))

class It:
    def __init__(self, n):
        self.n = n
        self.i = 0
    def __iter__(self):
        return self
    def __next__(self):
        if self.i >= self.n:
            raise StopIteration
        self.i += 1
        return self.i
print(list(It(3)), sum(It(4)), next(It(2)), [x for x in It(2)])
it = iter(It(2))
print(next(it), next(it), next(it, 'done'))
for a, b in zip(It(3), It(2)):
    print(a, b)
print(sorted(It(3), reverse=True), max(It(3)), tuple(It(2)))
try:
    with 3:
        pass
except TypeError as e:
    print(e)
