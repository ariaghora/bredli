# range with 1, 2 and 3 positive arguments
for i in range(5):
    print(i, end=' ')
print()
for i in range(2, 7):
    print(i, end=' ')
print()
for i in range(0, 10, 3):
    print(i, end=' ')
print()
for i in range(1, 20, 5):
    print(i, end=' ')
print()
for i in range(0, 10, 10):
    print(i, end=' ')
print()
for i in range(0, 10, 100):
    print(i, end=' ')
print()
for i in range(1):
    print('once', i)
for i in range(3, 4):
    print('one', i)
n: int = 4
for i in range(n):
    print(i * i, end=' ')
print()
for i in range(n, 2 * n, n // 2):
    print(i, end=' ')
print()
total: int = 0
for i in range(101):
    total += i
print(total)
