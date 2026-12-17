# Other ways of binding a variable that a nested function or lambda captures: `for` targets, `with ... as`, `except ... as`
# (unbound when the handler ends), a class definition, augmented assignment through `nonlocal`.
def for_target(xs):
    for x in xs:
        pass

    def last():
        return x

    return last()


print(for_target([1, 2, 3]))


def for_tuple(xs):
    fs = []
    for k, v in xs:
        fs.append(lambda: (k, v))
    return [f() for f in fs]


print(for_tuple([(1, 2), (3, 4)]))


class Ctx:
    def __enter__(self):
        return 7

    def __exit__(self, *a):
        return False


def with_as():
    with Ctx() as c:
        pass

    def get():
        return c

    return get()


print(with_as())


def except_as():
    try:
        raise ValueError("boom")
    except ValueError as e:
        msg = str(e)
        g = lambda: e.args
        inside = g()
    try:
        g()
    except NameError as u:
        return str(u), msg, inside


print(except_as())


def except_loop(n):
    out = []
    for i in range(n):
        try:
            raise ValueError(i)
        except ValueError as e:
            out.append(lambda: e.args[0])
            first = out[-1]()
            out.append(first)
    return out[1], out[3]


print(except_loop(2))


def class_def():
    class A:
        v = 5

    def f():
        return A.v

    return f()


print(class_def())


def class_method(n):
    class B:
        def m(self):
            return n

    return B().m()


print(class_method(3))


def counter():
    n = 0

    def inc():
        nonlocal n
        n += 1
        n *= 2
        return n

    return inc


c = counter()
print(c(), c(), c())


def acc():
    total = []

    def add(v):
        nonlocal total
        total += [v]
        return total

    return add


a = acc()
print(a(1), a(2))
