# string building: pyramid, str(i) concatenation, zero padding, multiplication table
def pad(n: int, width: int) -> str:
    s: str = str(n)
    while len(s) < width:
        s = '0' + s
    return s


def lpad(s: str, width: int) -> str:
    while len(s) < width:
        s = ' ' + s
    return s


def pyramid(rows: int) -> None:
    for i in range(1, rows + 1):
        print(' ' * (rows - i) + '*' * (2 * i - 1))


def counting(n: int) -> str:
    s: str = ''
    for i in range(1, n + 1):
        s += str(i)
        if i < n:
            s += ','
    return s


pyramid(5)
pyramid(1)
pyramid(0)
print(counting(10), len(counting(10)))
print(counting(0) == '', counting(1))
print(pad(7, 3), pad(123, 3), pad(12345, 3), pad(0, 2), pad(-5, 4))
for i in range(1, 6):
    for j in range(1, 6):
        print(lpad(str(i * j), 3), end='')
    print()
for i in range(1, 4):
    line: str = ''
    for j in range(1, 4):
        line += pad(i * j, 2) + ('' if j == 3 else ' | ')
    print(line)
stair: str = ''
for i in range(5):
    stair += str(i) * (i + 1)
    print(stair)
bar: str = ''
for i in range(0, 50, 10):
    bar = '#' * i + '.' * (40 - i)
    print('[' + bar + ']', len(bar))
