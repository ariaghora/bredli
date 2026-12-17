# isinstance with a type argument that is computed at run time: a variable, type(x), a nested tuple, a literal that is not a type
# (moved here from tests/reject/cont_isinstance_str_arg.py: isinstance(x, "int") is a TypeError at run time, as in python3)
class A:
    pass


class B(A):
    pass


class C:
    pass


def f() -> int:
    return 1


def show(g):
    try:
        print(repr(g()))
    except Exception as e:
        print("EXC", type(e).__name__, e)


a = A()
b = B()
c = C()
k = A
ks = [A, C]
show(lambda: isinstance(b, (C, (int, A))))
show(lambda: isinstance(c, (C, (int, A))))
show(lambda: isinstance(5, (C, (int, A))))
show(lambda: isinstance("s", (C, (int, A))))
show(lambda: isinstance("s", ((C,), (((str,),),))))
show(lambda: isinstance(3, (int, 4)))
show(lambda: isinstance("a", (int, 4)))
show(lambda: isinstance("a", (4, str)))
show(lambda: isinstance(b, 3))
show(lambda: isinstance(b, "A"))
show(lambda: isinstance(1, "int"))
show(lambda: isinstance(b, None))
show(lambda: isinstance(3, (int, None)))
show(lambda: isinstance("a", (int, None)))
show(lambda: isinstance(None, type(None)))
show(lambda: isinstance(3, type(None)))
show(lambda: isinstance(b, type(a)))
show(lambda: isinstance(a, type(b)))
show(lambda: isinstance(c, type(a)))
show(lambda: isinstance(b, k))
show(lambda: isinstance(c, k))
show(lambda: isinstance(b, ks[0]))
show(lambda: isinstance(c, ks[0]))
show(lambda: isinstance(c, tuple(ks)))
show(lambda: isinstance(b, (ks[1], k)))
show(lambda: isinstance(True, type(1)))
show(lambda: isinstance(1, type(True)))
show(lambda: isinstance(2 ** 70, type(3)))
show(lambda: isinstance(1.5, type(1)))
show(lambda: isinstance(1.5, type(2.5)))
show(lambda: isinstance([1], type([])))
show(lambda: isinstance((1,), type([])))
show(lambda: isinstance({}, type({})))
show(lambda: isinstance("s", type("")))
show(lambda: isinstance(KeyError("k"), type(LookupError("q"))))
show(lambda: isinstance(ValueError("x"), type(KeyError("y"))))
show(lambda: isinstance(A, type(A)))
show(lambda: isinstance(a, type(A)))
show(lambda: isinstance(f, type(f)))
show(lambda: isinstance(3, type(f)))
show(lambda: isinstance(b, type(a) + (int,)))
