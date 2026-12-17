# functions stored in a list and called in loops, comprehensions and nested calls
def inc(x: int) -> int:
    return x + 1


def dec(x: int) -> int:
    return x - 1


def sq(x: int) -> int:
    return x * x


ops = [inc, dec, sq]
for op in ops:
    print(op(5))
print(ops[2](ops[0](3)))
print(len(ops))
results = [op(10) for op in ops]
print(results)
print(sum(op(2) for op in ops))
