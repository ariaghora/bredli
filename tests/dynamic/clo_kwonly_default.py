# Keyword-only parameters whose default is not a constant, in nested functions and lambdas that capture variables of their enclosing
# function (the default is evaluated each time the def / lambda expression runs, in the enclosing scope).
LIMIT = 10


def outer(n):
    base = n * 2

    def inner(x, *, scale=base + 1, offset=LIMIT, tag="t", opt=None):
        return (x, scale, offset, tag, opt, base)

    return inner


f = outer(3)
print(f(1))
print(f(1, scale=5))
print(f(2, offset=1, tag="u", opt=[1]))
g = outer(4)
print(g(0), f(0))


def lam(n):
    k = n + 1
    return lambda x, *, d=k * 2, e=3: (x, d, e, k)


h = lam(5)
print(h(1), h(1, d=0), h(1, e=9, d=8))


def outer_list(items):
    seen = []

    def add(x, *, into=seen, times=len(items)):
        into.append(x)
        return times

    r = [add(i) for i in items]
    return r, seen


print(outer_list([1, 2, 3]))


def missing(n):
    def need(*, k, j=n):
        return (k, j)

    try:
        need()
    except TypeError as e:
        print(e)
    try:
        need(k=1, z=2)
    except TypeError as e:
        print(e)
    return need(k=7)


print(missing(4))


def ann(n):
    def inner(a: int, *, b: int = n + 1, c: str = str(n)) -> str:
        return "%d %d %s" % (a, b, c)

    return inner


print(ann(2)(1), ann(2)(1, b=7, c="z"))


# the case of the old tests/reject/fv_closure_kwonly_default.py: the default is a list built from the captured variable
def outer_old(n):
    def inner(*, k=[n]):
        return k

    return inner()


print(outer_old(1))


# one default object per execution of the def statement, shared by the calls of that closure
def shared(n):
    def inner(*, acc=[n]):
        acc.append(len(acc))
        return acc

    return inner


s1 = shared(0)
s2 = shared(0)
s1()
s1()
print(s1(), s2())
