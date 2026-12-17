# generator expressions are lazy: each item is produced, then consumed, before the next one (side effects interleave as in CPython)
def g(x: int) -> int:
    print("visit", x)
    return x


def pos(x: int) -> bool:
    print("test", x)
    return x > 0


def low(x: int) -> int:
    print("key", x)
    return -x


print(sum(g(x) for x in [1, 2, 3]))
print(min(g(x) for x in [3, 1, 2]))
print(max(g(x) for x in [3, 1, 2]))
print(any(pos(g(x)) for x in [-1, -2, 5, 7]))
print(all(pos(g(x)) for x in [4, 5, -1, 9]))
print(any(pos(g(x)) for x in [-1, -2]))
print(all(pos(g(x)) for x in [1, 2]))
print(sorted(g(x) for x in [3, 1, 2]))
print(sorted((g(x) for x in [3, 1, 2]), key=low))
print(list(g(x) for x in [1, 2]), tuple(g(x) for x in [3, 4]))
print(set(g(x) for x in [1, 1, 2]), frozenset(g(x) for x in [5, 5]))
print(min((g(x) for x in [3, 1, 2]), key=low))
print(max((g(x) for x in [3, 1, 2]), key=low))
print(min((g(x) for x in [3, 1]), default=0), max((g(x) for x in range(0)), default=-1))
print(sum(g(x) for x in range(3) if pos(x)))
print(sum(g(i * 10 + j) for i in range(2) for j in range(2) if pos(j)))
