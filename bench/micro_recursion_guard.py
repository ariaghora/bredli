# micro-benchmark of the recursion guard: a call tree whose body is almost only the call, so rt_enter / rt_leave is the main cost
# (the depths depend on the loop counter, so the C compiler cannot fold the calls away)
def down(n: int) -> int:
    if n == 0:
        return 0
    return down(n - 1) + 1


def tree(d: int) -> int:
    if d == 0:
        return 1
    return tree(d - 1) + tree(d - 1)


total = 0
for i in range(100000):
    total += down(500 + (i & 15))
print(total)
for j in range(4):
    total += tree(23 + (total & 1))
print(total)
