# a bool stored in an int or float slot stays a bool: printing shows True/False
i: int = True
j: int = False
f: float = True
g: float = False
print(i, j, f, g)
print(i, j, f, g, sep=' | ')
print(i)
print(j)
print(f)
print(g)
a: int = True
b: int = a
c: float = a
d: float = b
print(a, b, c, d)
e: int = 1
h: float = 1.0
print(e, h)
print(i, e, f, h)
k: int = i
m: float = f
print(k, m)
n: int = True
n2: int = n + 0
print(n, n2)
print(str(i), str(g))
assert i
assert not j
assert f
assert not g
print('done', end='')
print('!')
