# micro-benchmark of the overflow checks of + - * on int: the values come from a generator the C compiler cannot bound,
# so every operation keeps its check (a range-bounded loop counter would let a compiler drop it)
def step(x: int) -> int:
    return (x * 1103515245 + 12345) % 2147483648


def run(n: int) -> int:
    x = 1
    y = 7
    acc = 0
    for i in range(n):
        x = step(x)
        y = (y * 31 + x) % 1000003
        acc = acc + x - y
        acc = acc + (x & 65535) * (y & 4095)
        acc = acc - (x >> 3) + (y << 2)
        if acc > 4000000000000:
            acc = acc - 4000000000000
        if acc < -4000000000000:
            acc = acc + 4000000000000
    return acc


print(run(150000000))
