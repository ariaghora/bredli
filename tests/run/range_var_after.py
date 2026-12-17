# the loop variable keeps its last value after the loop
for i in range(5):
    pass
print(i)
for j in range(2, 10, 3):
    pass
print(j)
for k in range(10, 0, -4):
    pass
print(k)
last: int = -1
for i in range(3):
    last = i
print(i, last)
for i in range(100, 103):
    print('in loop', i)
print('after', i)


def final_value(n: int) -> int:
    v: int = -1
    for v in range(n):
        pass
    return v


print(final_value(1), final_value(10), final_value(2))
for i in range(1, 4):
    for j in range(i):
        pass
    print(i, j)
print(i, j)
