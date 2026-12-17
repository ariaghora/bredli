# list[int] hot operations: append, indexed reads/writes/swaps, and for-x-in-xs iteration
def run(n: int, rounds: int) -> int:
    xs: list[int] = []
    for i in range(n):
        xs.append((i * 1103515245 + 12345) & 0x7fffffff)
    total = 0
    for r in range(rounds):
        j = n - 1
        for i in range(n // 2):
            a = xs[i]
            b = xs[j]
            xs[i] = b + 1
            xs[j] = a - 1
            j -= 1
        s = 0
        for x in xs:
            s += x
        total += (s & 0x3fffffff) ^ r
    return total + xs[0] + xs[-1]


print(run(200000, 60))
