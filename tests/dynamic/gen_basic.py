def count(n):
    i = 0
    while i < n:
        yield i
        i += 1


def squares(xs):
    for x in xs:
        yield x * x
    return 99


def echo():
    got = yield 1
    while True:
        got = yield got


def outer():
    r = yield from squares([1, 2, 3])
    yield r


def fin():
    try:
        yield 'a'
        yield 'b'
    finally:
        print('cleanup')


for v in count(3):
    print(v)
print(list(squares([0, 1, 2, 3])))
print(sum(count(5)))
g = echo()
print(g.send(None))
print(g.send(10))
print(g.send('x'))
print(list(outer()))
h = fin()
print(h.__next__())
h.close()
print(list(fin()))
try:
    g2 = count(1)
    g2.__next__()
    g2.__next__()
except StopIteration:
    print('stop')
