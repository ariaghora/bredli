# range() with a bound or a step beyond int64 in for loops, comprehensions and generator expressions (python3 iterates it exactly)
for i in range(2 ** 70, 2 ** 70 + 2):
    print(i)
for i in range(2 ** 70 + 6, 2 ** 70, -2):
    print(i)
for i in range(-2 ** 70, -2 ** 70 - 5, -2):
    print(i)
for i in range(2 ** 70, 2 ** 70):
    print('never')
for i in range(2 ** 70, 2 ** 70 - 3):
    print('never')
for i in range(2 ** 70, 2 ** 70 + 3, -1):
    print('never')

# ranges that cross the int64 boundary
for i in range(2 ** 63 - 2, 2 ** 63 + 2):
    print(i)
for i in range(-2 ** 63 - 2, -2 ** 63 + 2):
    print(i)
for i in range(2 ** 63 + 2, 2 ** 63 - 3, -1):
    print(i)
for i in range(0, 3 * 2 ** 63, 2 ** 63):
    print(i)
for i in range(-2 ** 63, 2 ** 63 + 3, 2 ** 62 + 1):
    print(i)
for i in range(2 ** 63 - 1, -2 ** 63 - 3, -2 ** 63 + 5):
    print(i)

# every bound inside int64, at its edges
for i in range(-2 ** 63, -2 ** 63 + 3):
    print(i)
for i in range(2 ** 63 - 3, 2 ** 63):
    print(i)

# a huge count ends with break
n: int = 0
for i in range(2 ** 64):
    n += 1
    if n == 4:
        break
print(i, n)
for i in range(2 ** 70, 2 ** 71, 2 ** 68):
    print(i)
for i in range(1, 2 ** 64 + 1, 2 ** 63):
    print(i)

# the variables the bounds came from may change in the body
b: int = 2 ** 70
for i in range(b, b + 3):
    b = 5
    print(i)
x: int = 2 ** 64
for x in range(x, x + 2):
    print(x)

# comprehensions and generator expressions
print([i for i in range(2 ** 63 - 2, 2 ** 63 + 2)])
print([i * 2 for i in range(-2 ** 63 - 1, -2 ** 63 + 2) if i % 2 == 0])
print(list(i - 2 ** 70 for i in range(2 ** 70, 2 ** 70 + 4)))
print(sum(i % 1000 for i in range(2 ** 64, 2 ** 64 + 100)))
print(any(i > 2 ** 64 for i in range(2 ** 64, 2 ** 64 + 2)), all(i > 2 ** 64 for i in range(2 ** 64, 2 ** 64 + 2)))
