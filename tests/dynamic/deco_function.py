def deco(f):
    return f


def logged(f):
    def wrapper(*args):
        print("call", f.__name__, args)
        r = f(*args)
        print("ret", r)
        return r

    return wrapper


def times(n):
    def d(f):
        def w(x):
            return f(x) * n

        return w

    return d


@deco
def g(x):
    return x


@logged
def work(x):
    return x * 2


@times(3)
@logged
def triple(x):
    return x + 1


@staticmethod
def f(x: int) -> int:
    return x


print(g(1))
print(work(2))
print(triple(4))
print(f(5))
