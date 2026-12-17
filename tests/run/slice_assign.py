# Slice assignment on a list.
xs = [1, 2, 3, 4]
xs[0:2] = [9]
print(xs)
ys = [1, 2, 3, 4]
ys[::2] = [0, 0]
print(ys)
zs = [1, 2, 3, 4]
zs[1:3] += [5]
print(zs)
ws = [1, 2, 3, 4]
del ws[1:3]
print(ws)

a = [1, 2, 3, 4, 5]
a[1:3] = [10, 20, 30]
print(a)
a[:2] = []
print(a)
a[::2] = [0, 0]
print(a)
a[:] = [7, 8]
print(a)
a[5:] = [9]
print(a)
b = list(range(10))
b[::-1] = list(range(10))
print(b)
b[1:1] = [1, 2]
print(b)
c = [1, 2, 3]
try:
    c[::2] = [1]
except ValueError as err:
    print('ValueError', err)
c[0:0] = c
print(c)
c[1:3] *= 2
print(c)

d = list(range(10))
del d[2:4]
print(d)
del d[::2]
print(d)
del d[:]
print(d)
e = list(range(6))
del e[::-2]
print(e)
del e[10:]
print(e)
f = list(range(10))
del f[7:2]
del f[-3:]
f[-2:-1] = [100, 101]
print(f)
