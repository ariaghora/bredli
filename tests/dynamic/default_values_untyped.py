def collect(x, acc=[]):
    acc.append(x)
    return acc


print(collect(1))
print(collect(2))
print(collect("s", []))

BASE = 5


def f(a, b=BASE * 2, c=[1, 2], d={"k": 1}):
    d[a] = b
    c.append(a)
    return (a, b, c, d)


print(f(1))
print(f(2, 3))
print(f("x", c=[0]))
fn = f
print(fn(7))
print(fn(8))

g = lambda x, k=[]: (k.append(x), len(k))[1]
print(g(1), g(2), g(3, []))
h = lambda x, y=BASE + 1: x * y
print(h(2), h(2, 3))


class C:
    def m(self, v, acc=[]):
        acc.append(v)
        return len(acc)


c1 = C()
c2 = C()
print(c1.m(1), c2.m(2), c1.m(3))


def u(a, *, b=[1]):
    b.append(a)
    return len(b)


print(u(1), u(2))
v = u
print(v(3))


def helper(x: int) -> int:
    return x + 1


def apply(val: int, cb=helper) -> int:
    return cb(val)


print(apply(1))
print(apply(2, lambda q: q * 10))
