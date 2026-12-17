# Reading contradicted list elements into typed slots: subscript, loop, unpacking, comprehension, sorted, pop, copy.
# warning: 4: xs is declared list[int] at line 3, but str is appended here [-Wannotation]
xs: list[int] = [1]
xs.append("a")
print(xs)
y: int = xs[1]
print(y)
for v in xs:
    z: int = v
    print(z)
p, q = xs
w: int = q
print(w)
ys = [v for v in xs]
u: int = ys[0]
print(u)
srt = sorted(xs, key=str)
t: int = srt[0]
print(t)
last: int = xs.pop()
print(last)
cp = xs.copy()
c: int = cp[0]
print(c)
