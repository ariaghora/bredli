# range with negative step, negative bounds and descending loops
for i in range(10, 0, -1):
    print(i, end=' ')
print()
for i in range(10, 0, -3):
    print(i, end=' ')
print()
for i in range(-1, -6, -2):
    print(i, end=' ')
print()
for i in range(-5, -1):
    print(i, end=' ')
print()
for i in range(-3, 3):
    print(i, end=' ')
print()
for i in range(5, -6, -5):
    print(i, end=' ')
print()
for i in range(3, 3, -1):
    print('never')
for i in range(0, -3, -1):
    print(i, end=' ')
print()
for i in range(9, 0, -9):
    print(i, end=' ')
print()
step: int = -4
for i in range(20, 0, step):
    print(i, end=' ')
print()
for i in range(-10, -30, -7):
    print(i, end=' ')
print()
