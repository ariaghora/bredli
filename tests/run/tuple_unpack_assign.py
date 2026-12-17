# tuple and list targets in assignments: swaps, nested, starred, attributes, subscripts, chained, generic iterables
a: int = 1
b: int = 2
a, b = b, a
print(a, b)
x, y, z = 1, "two", 3.5
print(x, y, z)
(p, q), r = (1, 2), 3
print(p, q, r)
[m, n] = [10, 20]
print(m, n)
lst = [0, 0, 0]
lst[0], lst[2] = 5, 7
print(lst)
lst[0], lst[1] = lst[1], lst[0]
print(lst)
first, *rest = [1, 2, 3, 4]
print(first, rest)
*init, last = (1, 2, 3)
print(init, last)
h, *mid, t = list("abcde")
print(h, mid, t)
s1, s2 = list("xy")
print(s1, s2)
k1, k2 = {"a": 1, "b": 2}
print(k1, k2)
u, v = range(2)
print(u, v)
i = j = 0
c, d = e, f = 1, 2
print(c, d, e, f)
xs = [1, 2]
[a1, b1] = xs
print(a1, b1)
values = [1, "a"]
vx, vy = values
print(vx, vy)
(only,) = [42]
print(only)
((n1, n2), (n3, *n4)), n5 = ((1, 2), (3, 4, 5)), 6
print(n1, n2, n3, n4, n5)
one = [1]
e1, *e2 = one
print(e1, e2)


class Pair:
    def __init__(self) -> None:
        self.a = 0
        self.b = 0


pr = Pair()
pr.a, pr.b = 3, 4
print(pr.a, pr.b)
pr.a, pr.b = pr.b, pr.a
print(pr.a, pr.b)


def swap(a: int, b: int) -> int:
    a, b = b, a
    t1, t2 = a * 2, b * 3
    return t1 - t2


print(swap(1, 2))


def fib(n: int) -> int:
    f0, f1 = 0, 1
    for _ in range(n):
        f0, f1 = f1, f0 + f1
    return f0


print(fib(30))


def pair() -> tuple[int, str]:
    return 7, "seven"


pn, ps = pair()
print(pn, ps)
# the right side is evaluated completely before any target is assigned
g1, g2 = 1, 2
g1, g2 = g2, g1 + g2
print(g1, g2)
*sa, sb = list("xyz")
print(sa, sb)
