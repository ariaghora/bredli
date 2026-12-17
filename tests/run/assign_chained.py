# chained assignment, simple reassignment and swap through a temporary
a = b = 5
print(a, b)
b += 1
print(a, b)
s = t = 'x'
s += 'y'
print(s, t)
x: int = 3
y: int = 4
tmp: int = x
x = y
y = tmp
print(x, y)
c = d = e = 9
c += 1
print(c, d, e)
p: float = 1.5
q: float = 2.5
tmp2: float = p
p = q
q = tmp2
print(p, q)
u: str = 'left'
v: str = 'right'
tmp3: str = u
u = v
v = tmp3
print(u, v)
n: int = 1
n = n + n
n = n * n + n
print(n)
flag = g = True
print(flag, g)
fib_a: int = 0
fib_b: int = 1
for i in range(10):
    nxt: int = fib_a + fib_b
    fib_a = fib_b
    fib_b = nxt
print(fib_a, fib_b)
