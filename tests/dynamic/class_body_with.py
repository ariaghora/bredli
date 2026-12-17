class CM:
    def __enter__(self):
        return 5

    def __exit__(self, *a):
        return False


def f():
    class A:
        with CM() as c:
            v = 1

    return A


A = f()
print(A.v, A.c)
