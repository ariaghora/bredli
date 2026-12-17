# strings built in loops with += and str(i)
s: str = ''
for i in range(10):
    s += str(i)
print(s, len(s))
t: str = ''
for i in range(1, 6):
    t += str(i) + ','
print(t)
u: str = ''
for i in range(-3, 4):
    u += str(i) + ' '
print(u, len(u))
v: str = ''
for i in range(100):
    v += str(i)
print(v)
print(len(v))
r: str = ''
k: int = 0
while k < 5:
    r = str(k) + r
    k += 1
print(r)
w: str = ''
for i in range(5):
    w += 'ab' * i + '|'
print(w)
z: str = ''
for i in range(3):
    z += str(i * 1.5) + ';'
print(z)
q: str = ''
for i in range(5):
    q += str(i > 2) + ' '
print(q)
