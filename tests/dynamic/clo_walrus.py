# Assignment expressions in functions that have closures: the target is captured, global, or bound inside a comprehension.
def outer(xs):
    if (n := len(xs)) > 1:
        pass

    def get():
        return n

    return get()


print(outer([1, 2, 3]))


def outer2(xs):
    f = lambda: (m := 5) + 1
    return f()


print(outer2([]))


def outer3(xs):
    total = 0

    def add(v):
        nonlocal total
        if (t := total + v) > 3:
            total = t
        return t

    return [add(x) for x in xs], total


print(outer3([1, 2, 3]))


def outer4(xs):
    out = []
    while (v := len(xs)) > 0:
        out.append(v)
        xs = xs[1:]

        def peek():
            return v

        out.append(peek())
    return out


print(outer4([1, 2, 3]))


def g():
    global GG
    if (GG := 4) > 3:
        return GG


GG = 0
print(g(), GG)


def outer5(xs):
    res = [y for x in xs if (y := x * 2) > 2]

    def last():
        return y

    return res, last()


print(outer5([1, 2, 3]))
