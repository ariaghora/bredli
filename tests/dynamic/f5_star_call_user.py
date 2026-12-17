def f(a, b=2, *, c=3):
    return (a, b, c)


kw = {'b': 5, 'c': 6}
print(f(1, **kw))
print(f(a=1, **{'c': 9}))
print(f(**{'a': 1}, c=4))
args = (1, 2)
print(f(*args, **{'c': 7}))
print(f(*[1], *(2,), **kw))


def g(a, b, *rest, **kws):
    return (a, b, rest, kws)


print(g(1, 2, 3, x=4))
d = {'x': 1, 'y': 2}
print(g(1, 2, **d))
print(g(*[1, 2, 3], **d, z=3))
print(g(*'ab', *[0, 1, 2], **{}))


def h(x, y):
    return x + y


for call in (lambda: h(1, **{'x': 2}), lambda: h(1, 2, **{'z': 2}), lambda: h(**{1: 2}), lambda: h(**3), lambda: h(**[1]),
             lambda: h(*5), lambda: h(**{'x': 1}), lambda: h(**{'x': 1, 'y': 2, 'z': 3})):
    try:
        print(call())
    except TypeError as e:
        print('TypeError', e)


def var(*args, **kw):
    return (args, kw)


print(var())
print(var(1, a=2))
x = var(*(1, 2), *[3], **{'a': 1}, **{'b': 2})
print(x)
try:
    var(**{'a': 1}, **{'a': 2})
except TypeError as e:
    print(e)


def call(fn, *a, **k):
    return fn(*a, **k)


print(call(var, 1, 2, z=3))
print(call(f, 1, c=0))
print(call(lambda p, q=3: p + q, 1), call(lambda p, q=3: p + q, p=1, q=10))
lam = lambda *a, **k: (a, k)
print(lam(1, 2, x=3))
print(lam(*[1, 2], **{'x': 3}))
print((lambda a, b=1: (a, b))(**{'a': 5}))


def typed(a: int, b: int = 2, *rest: int, c: int = 3, **kw: str) -> str:
    return f'{a} {b} {rest} {c} {kw}'


kw2 = {'c': 5, 'z': 'q'}
print(typed(1, **kw2))
print(typed(1, 2, 3, 4, **kw2))
print(typed(*[1, 9], c=0))
xs: list[int] = [7, 8]
print(typed(*xs, **{'k': 'v'}))
print(typed(a=1, **{'b': 4}))


def partial(func, /, *args, **keywords):
    def newfunc(*fargs, **fkeywords):
        newkeywords = {**keywords, **fkeywords}
        return func(*args, *fargs, **newkeywords)
    return newfunc


def four(a, b, c=0, d=0):
    return (a, b, c, d)


p = partial(four, 1, d=4)
print(p(2), p(2, c=3), p(2, d=5))
q = partial(p, 9)
print(q())
