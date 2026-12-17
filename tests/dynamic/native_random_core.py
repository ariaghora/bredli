import _random


def show(seed):
    r = _random.Random(seed)
    print(seed, r.random(), r.random(), r.getrandbits(1), r.getrandbits(31), r.getrandbits(32), r.getrandbits(33))
    print(r.getrandbits(64), r.getrandbits(100))


for s in [0, 1, 42, 12345, 2**31, 2**32, 2**33 + 5, -7, 2**62, 1.5, True]:
    show(s)

r = _random.Random(42)
print(r.getrandbits(0))
st = r.getstate()
print(len(st), st[-1], st[0], st[1])
a = [r.random() for _ in range(3)]
r.setstate(st)
b = [r.random() for _ in range(3)]
print(a == b)
r.seed(0)
print(r.random())
r.seed(2**40)
print(r.random())

for bad in [-1, 1.5, 'x']:
    try:
        r.getrandbits(bad)
    except Exception as e:
        print(type(e).__name__, e)
try:
    r.setstate((1, 2))
except Exception as e:
    print(type(e).__name__, e)
try:
    r.setstate([1])
except Exception as e:
    print(type(e).__name__, e)
t = list(st)
t[-1] = 1000
try:
    r.setstate(tuple(t))
except Exception as e:
    print(type(e).__name__, e)
