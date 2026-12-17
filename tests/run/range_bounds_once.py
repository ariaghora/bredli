# range bounds are evaluated exactly once, before the first iteration
def bound(name: str, v: int) -> int:
    print('bound', name)
    return v


for i in range(bound('stop', 3)):
    print('i', i)
for i in range(bound('start', 1), bound('stop', 4)):
    print('i', i)
for i in range(bound('a', 10), bound('b', 0), bound('c', -4)):
    print('i', i)
n: int = 3
for i in range(n):
    n += 10
    print(i, n)
m: int = 5
for i in range(m - 2, m + 2):
    m = 0
    print(i, m)
limit: int = 4
for i in range(limit):
    limit = 100
print(i, limit)
s: int = 1
for i in range(0, 10, s):
    s = 5
    print(i, end=' ')
print()
