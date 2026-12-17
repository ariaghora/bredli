# and/or return the bool operand as is; truthiness and not on bool-holding slots
def show(name: str, v: int) -> int:
    print('eval', name)
    return v


t: int = True
f: int = False
n: int = 5
z: int = 0
print(t and n, n and t, f and n, n and f, z and t, t and z)
print(t or n, n or t, f or n, n or f, z or t, z or f, f or f, f or z)
print(t and t, f and f, t or f, f or t)
print(t and n and t, t and f and n, f or z or t, f or z or f)
print(t and n or f, f and n or t, f or t and n)
print(not t, not f, not not t, not n, not z)
x: int = t and n
y: int = f or n
w: int = n and t
v: int = z or f
print(x, y, w, v)
print(show('a', True) and show('b', 2))
print(show('c', False) or show('d', True))
print(show('e', False) and show('f', 2))
print(show('g', True) or show('h', 2))
g: float = True
h: float = False
print(g and 2.5, g or 2.5, h and 2.5, h or 2.5, 0.0 or g, 0.0 or h, 1.5 and g, 1.5 and h)
print(g and h, g or h, h or g)
if t:
    print('t is true')
if f:
    print('f is true')
else:
    print('f is false')
if g and not h:
    print('g and not h')
cnt: int = 0
w2: int = True
while w2:
    cnt += 1
    w2 = cnt < 3
print(cnt, w2)
