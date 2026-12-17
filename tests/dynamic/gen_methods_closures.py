class C:
    def __init__(self, n):
        self.n = n
    def count(self):
        for i in range(self.n):
            yield i * self.n
    def echo(self):
        v = None
        while True:
            v = yield v
            if v is None:
                return

def outer(k):
    total = 0
    def inner(m):
        nonlocal total
        for i in range(m):
            total += i + k
            yield total
    return inner

c = C(3)
print(list(c.count()))
e = c.echo()
next(e)
print(e.send(4), e.send(5))
try:
    e.send(None)
except StopIteration:
    print('end')
f = outer(10)
print(list(f(3)), list(f(2)))

def g():
    print((yield 1))
    y = (yield 2) + 1
    print(y)
    z = [(yield 3), 4]
    print(z)
gg = g()
print(next(gg)); print(gg.send('a')); print(gg.send(10)); print(gg.send('q'))
