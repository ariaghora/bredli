# a float variable that holds an int and later a float (and back), through augmented assignment
f: float = 1
print(f)
f += 0.5
print(f)
f = 2
print(f)
f *= 3
print(f)
f /= 4
print(f)
f = 7
f //= 2
print(f)
f %= 2
print(f)
f = 3
f **= 3
print(f)
f -= 27
print(f)
f += 1
print(f)
f = f + 0.0
print(f)
f = 9
f //= 2.0
print(f)
t: float = 0
for i in range(5):
    t += 1
print(t)
t += 0.25
print(t)
u: float = 0
for i in range(4):
    u += i
    print(i, u)
v: float = 0
for i in range(1, 4):
    v += i * 0.5
    print(i, v)
w: float = 1
for i in range(6):
    w = w * 2 if i < 3 else w / 2
    print(i, w)
