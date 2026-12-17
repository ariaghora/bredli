# locals without annotations get their type from inference; reassignment keeps the type
n = 5
n = n + 1
print(n)
f = 1.5
f = f * 2
print(f)
s = 'ab'
s = s + 'c'
print(s)
b = n > 3
b = not b
print(b)
x = n / 2
print(x)
y = n // 2
print(y)
z = n * 1.0
print(z)
w = 'a' if n else 'b'
print(w)
m = max(n, 10)
print(m)
k = len(s) + n
print(k)
q = abs(-3) + True
print(q)
t = str(n) + str(f)
print(t)
r = n < 10 and n > 0
print(r)


def compute(a: int, b: float) -> float:
    c = a + b
    d = c * 2
    e = int(d) + a
    return d + e


print(compute(1, 0.5))
