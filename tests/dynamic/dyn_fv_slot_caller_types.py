# a rebound name called with different argument types by a caller defined before the rebinding
def plus1(x):
    return x + 1


def negate(x):
    return -x


op = plus1


def run(v):
    return op(v)


print(run(1), run(2.5), run(True))
op = negate
print(run(1), run(2.5), run(True))
op = lambda x: str(x) + "?"
print(run(1), run([1]))
