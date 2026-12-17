# swapping variables of different types through a temporary; every variable ends up with several types
a = 1
b = "x"
c = [3]
tmp = a
a = b
b = c
c = tmp
print(a, b, c, type(a).__name__, type(b).__name__, type(c).__name__)
tmp = a
a = b
b = c
c = tmp
print(a, b, c)
for i in range(3):
    tmp = a
    a = b
    b = c
    c = tmp
    print(i, a, b, c)
