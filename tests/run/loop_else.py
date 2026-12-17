# The else clause of for and while loops.
def find(xs: list[int], t: int) -> str:
    for x in xs:
        if x == t:
            break
    else:
        return 'missing'
    return 'found'


print(find([1, 2, 3], 2), find([1, 2, 3], 9))
for i in range(3):
    pass
else:
    print('else ran', i)
for i in range(3):
    if i == 1:
        break
else:
    print('no')
n = 0
while n < 3:
    n += 1
else:
    print('while else', n)
while n < 10:
    n += 1
    if n == 5:
        break
else:
    print('never')
print(n)
for i in range(3):
    for j in range(3):
        if j == 2:
            break
    else:
        print('inner else')
        continue
    print('after inner', i)
    break
else:
    print('outer else')
empty: list[int] = []
for x in empty:
    pass
else:
    print('empty else')
while n > 100:
    pass
else:
    print('while skipped body, else ran')


def primes(limit: int) -> list[int]:
    out: list[int] = []
    for c in range(2, limit):
        for d in range(2, c):
            if c % d == 0:
                break
        else:
            out.append(c)
    return out


print(primes(30))


def nested_try(xs: list[int]) -> int:
    for x in xs:
        try:
            if x > 2:
                break
        finally:
            print('fin', x)
    else:
        return -1
    return x


print(nested_try([1, 2, 3, 4]), nested_try([1]))
for k in range(2):
    while True:
        break
    else:
        print('never printed')
    print('k', k)
