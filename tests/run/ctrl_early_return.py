# early return from loops and branches, -> None functions with bare return
def first_divisor(n: int) -> int:
    for d in range(2, n):
        if n % d == 0:
            return d
    return n


def find_pair(target: int) -> str:
    for i in range(1, 20):
        for j in range(i, 20):
            if i * j == target:
                return str(i) + 'x' + str(j)
    return 'none'


def announce(n: int) -> None:
    if n < 0:
        print('negative, stop')
        return
    print('value', n)
    if n == 0:
        return
    print('positive')


def loop_return() -> int:
    i: int = 0
    while True:
        i += 1
        if i * i > 200:
            return i


print(first_divisor(91), first_divisor(97), first_divisor(2), first_divisor(1))
print(find_pair(42), find_pair(97), find_pair(1))
announce(-1)
announce(0)
announce(5)
print(loop_return())
