# augmented assignment with every operator on floats, and int operands
f: float = 10.0
f += 2.5
print(f)
f -= 0.5
print(f)
f *= 3.0
print(f)
f /= 4.0
print(f)
f //= 2.0
print(f)
f = 7.5
f %= 2.0
print(f)
f **= 2
print(f)
f = 2.0
f **= 3
print(f)
g: float = -7.5
g //= 2.0
print(g)
g = -7.5
g %= 2.0
print(g)
g = 7.5
g //= -2.0
print(g)
g = 7.5
g %= -2.0
print(g)
h: float = 1.0
h += 1
h *= 3
h -= 2
h /= 2
print(h)
h //= 1
h %= 5
print(h)
k: float = 0.5
for i in range(5):
    k /= 2
    k += 1
print(k)
m: float = 1.0
m /= 4
m *= 8
print(m)
