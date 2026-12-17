def f(n):
    print('f', n)
    return n * 10

def g(a):
    x = f(a) + (yield 1)
    print(x)
    y = [f(a + 1), (yield 2), f(a + 2)]
    print(y)
    print(f(a), (yield 3))

h = g(1)
print(next(h)); print(h.send(5)); print(h.send('z'))
try:
    h.send('q')
except StopIteration:
    print('end')
