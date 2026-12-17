# del of local names.
def f(n: int) -> int:
    a = n
    b = n + 1
    del a
    a = b * 2
    return a


x = 1
y = 2
del x
x = y + 10
print(x, f(3))

for i in range(3):
    t = i * 2
    print(t)
    del t
total = 0
for i in range(3):
    v = i
    if i == 1:
        del v
        v = 100
    total += v
print(total)
w = 5
del w, y
print(f(1))
items = [1, 2, 3]
if len(items) > 2:
    z = 1
    del z
z = 3
print(z)
del (z, x)
