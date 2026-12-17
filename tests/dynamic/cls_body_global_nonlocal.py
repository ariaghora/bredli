n = 0


class A:
    global n
    n = 1
    m = 5


print(A.m, n, hasattr(A, 'n'))


def f():
    v = 10

    class B:
        nonlocal v
        v = v + 1
        w = v

    return v, B.w


print(f())
