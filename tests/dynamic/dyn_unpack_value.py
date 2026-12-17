# unpacking where the types are not known: untyped parameters (one copy per argument types), mixed lists, fields
def swap(a, b):
    a, b = b, a
    return a, b


def total(pairs):
    t = 0
    for x, y in pairs:
        t += x * y
    return t


def firstlast(xs):
    f, *m, l = xs
    return f, m, l


print(swap(1, 2))
print(swap("a", 2.5))
print(total([(1, 2), (3, 4)]))
print(total([(1.5, 2), (3, 4)]))
print(firstlast([1, 2, 3, 4]))
print(firstlast("hello"))
print(firstlast((1.5, "x")))
vals = [1, "two", 3.0, None, [4], (5, 6)]
for v in vals:
    if isinstance(v, tuple):
        p, q = v
        print(p, q)
m = [(1, "a"), (2.5, None)]
print([x for x, y in m], [y for x, y in m])


class Box:
    def __init__(self, a, b):
        self.a, self.b = a, b

    def swap(self):
        self.a, self.b = self.b, self.a


bx = Box(1, "z")
bx.swap()
print(bx.a, bx.b)
