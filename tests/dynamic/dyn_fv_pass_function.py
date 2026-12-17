# functions passed as arguments: named functions and lambdas
def inc(x):
    return x + 1


def apply(f, x):
    return f(x)


def apply_twice(f, x):
    return f(f(x))


def map_list(f, xs):
    return [f(x) for x in xs]


print(apply(inc, 1), apply_twice(inc, 1), apply(inc, 1.5))
print(apply(lambda x: x * 3, 4), apply_twice(lambda s: s + s, "ab"))
print(map_list(inc, [1, 2, 3]), map_list(lambda x: x * x, [1.5, 2]))
