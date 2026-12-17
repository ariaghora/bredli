# F8: lambdas created in a comprehension at module level and in functions (closures over the comprehension variable,
# defaults evaluated for every item).
fs = [lambda: i for i in range(3)]
print([f() for f in fs])

gs = [lambda i=i: i for i in range(3)]
print([g() for g in gs])

hs = [lambda x, k=[]: k.append(x) or k for x in range(3)]
print([h(1) for h in hs])
print(len(hs))

xs = [x for x in range(4) if (lambda k={}: x)]
print(xs)

ws = [lambda: (a, b) for a in range(2) for b in 'xy']
print([w() for w in ws])

ds = {n: (lambda: n) for n in range(3)}
print([ds[n]() for n in ds])

ss = {(lambda: j)() for j in range(4)}
print(sorted(ss))

es = [lambda: i for i, _ in enumerate('abc')]
print([e() for e in es])

zs = [lambda: (p, q) for p, q in zip([1, 2], [3, 4])]
print([z() for z in zs])

rs = [lambda: r for r in reversed([1, 2, 3])]
print([r() for r in rs])

print([[(lambda: i * j)() for j in range(3)] for i in range(3)])


def make(n):
    return [lambda: i + n for i in range(3)]


print([f() for f in make(10)])


def make2(n):
    return [lambda m, k=n: m + k + i for i in range(3)]


print([f(1) for f in make2(5)])


class C:
    def m(self, n):
        return [lambda: (self.v, i) for i in range(n)]

    v = 7


print([f() for f in C().m(2)])
