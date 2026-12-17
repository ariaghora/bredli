# F8/F9: a lambda whose body holds a yield is a generator function (CPython's _collections_abc builds `generator` this way).
g = lambda: (yield)
it = g()
print(next(it))
it2 = (lambda n: (yield n))(5)
print(next(it2))


def mk(a):
    return lambda b: (yield a + b)


print(next(mk(1)(2)))
print(g.__name__)
print([x for x in (lambda: (yield 3))()])
