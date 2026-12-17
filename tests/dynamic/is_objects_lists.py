# `a is b` between Values that only ever hold instances, None and bools is exact (identity), as in CPython: list elements, loop
# variables, parameters, returns, class hierarchies and classes with special methods
class P:
    pass


class Q(P):
    pass


class V:
    def __init__(self, n):
        self.n = n

    def __eq__(self, other):
        return isinstance(other, V) and self.n == other.n

    def __hash__(self):
        return 1

    def __add__(self, other):
        return self


p = P()
q = Q()
items = [p, q, p]
print(items[0] is items[2], items[0] is items[1])
v = V(1)
w = V(1)
mixed = [p, q, p, None, True, v, w, v, False]
for i in range(len(mixed)):
    row = []
    for j in range(len(mixed)):
        row.append(mixed[i] is mixed[j])
    print(i, row)
print(v is w, v is v, v == w, p is q, p is not q)
a = [p, q]
b = a
c = [p, q]
print(a is b, a is c, a[0] is c[0], a[1] is b[1], a[0] is a[1])
for x in mixed:
    print(x is p, x is not None, x is True)
grid = [[p, q], [q, p]]
print(grid[0][0] is grid[1][1], grid[0][1] is grid[1][0], grid[0][0] is grid[0][1])
copy = list(mixed)
print(copy[0] is mixed[0], copy[5] is mixed[6], copy[5] is mixed[7], mixed[:3][1] is q)


def make(kind):
    if kind == 0:
        return P()
    return Q()


def first(xs):
    return xs[0]


def same(x, y):
    return x is y


m1 = make(0)
m2 = make(1)
print(same(m1, m1), same(m1, m2), same(first([m1, m2]), m1), same(first([m2, m1]), m1))
