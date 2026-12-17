# a slot changes its tag as it is assigned: bool, int, float, and augmented assignment results
def is_pos(x: int) -> bool:
    return x > 0


def pick(n: int) -> float:
    r: float = False
    if n == 1:
        r = True
    elif n == 2:
        r = 7
    elif n == 3:
        r = 0.25
    return r


i: int = True
print(i)
i += 1
print(i)
i += True
print(i)
j: int = False
j -= 1
print(j)
k: int = True
k *= 3
print(k)
k //= 2
print(k)
m: int = True
m <<= 3
print(m)
m %= 5
print(m)
p: int = True
p **= 3
print(p)
r: int = True
s: int = False
r &= s
print(r)
r |= True
print(r)
r ^= True
print(r)
r ^= 1
print(r)
r >>= 0
print(r)
r &= True
print(r)
u: int = True
u >>= 1
print(u)
f: float = True
print(f)
f = 2
print(f)
f = 2.5
print(f)
f = False
print(f)
f += 1
print(f)
f += 0.5
print(f)
f = True
f /= 2
print(f)
g: float = True
g += g
print(g)
g -= True
print(g)
g *= False
print(g)
g += 0.0
print(g)
x: float = True
for step in range(6):
    print(step, x)
    if step == 0:
        x = 2
    elif step == 1:
        x = 2.5
    elif step == 2:
        x = False
    elif step == 3:
        x = x + 1
    else:
        x = x > 0.5
v: int = 0
v = 3 > 2
print(v)
v = is_pos(-3)
print(v)
v = v + 1
print(v)
q: float = is_pos(1)
print(q)
q = q + q
print(q)
for n in range(5):
    print(n, pick(n))
