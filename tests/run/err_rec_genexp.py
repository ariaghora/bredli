# a generator expression runs in a frame of its own in CPython: recursion through sum(... for ...) has room for ~499 levels, not 998
def total(n: int) -> int:
    if n == 0:
        return 0
    return 1 + sum(total(n - 1) for _ in range(1))


def total_comp(n: int) -> int:
    if n == 0:
        return 0
    return 1 + sum([total_comp(n - 1) for _ in range(1)])


print(total(400))
print(total_comp(900))
print(total(600))
