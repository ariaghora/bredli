# A name that a function binds by `import` / `from ... import` and a nested function or lambda uses (types.py, _py_warnings.py).
def outer():
    import math

    def inner(x):
        return math.sqrt(x)

    return inner(16.0), inner(9.0)


print(outer())


def outer2():
    import math as m
    from math import floor

    def inner(x):
        def deeper(y):
            return floor(y) + m.floor(x)

        return deeper(x + 0.5)

    return inner(2.25)


print(outer2())


def outer3():
    import math
    from math import pi

    def a():
        return math.floor(pi)

    def b():
        return a() + math.floor(2.5)

    f = lambda y: y + 1
    return a(), b(), f(1)


print(outer3())


def outer4():
    import math
    f = lambda y: math.floor(y)
    return f(2.5)


print(outer4())


def outer5(n):
    from math import floor
    return [(lambda v: floor(v) + n)(i + 0.5) for i in range(3)]


print(outer5(1))


# the same import in both branches, keyword-only defaults, lambdas, nested lambdas
def outer6(n, flag):
    if flag:
        import math
    else:
        import math
    k = n + 1

    def pick(x, *, scale=k * 2):
        return math.floor(x) * scale

    g = lambda y, z=n: (math.floor(y + k), z)

    def nested():
        def deep():
            return lambda: math.ceil(k + 0.5)

        return deep()()

    return pick(2.5), g(1.5), nested()


print(outer6(3, True))


class Holder:
    def method(self, v):
        import math

        def helper():
            return math.floor(v)

        return helper()


print(Holder().method(4.5))
