# expect-error: depends on CPython's object caching
class Box:
    pass


def same(a, b):
    return a is b


print(same(Box(), Box()), same("ab", "a" + "b"))
