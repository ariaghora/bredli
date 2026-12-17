class A:
    def m(self):
        return 1


class B:
    def __call__(self):
        return 1


def f():
    return 1


def show(g):
    try:
        print(repr(g()))
    except Exception as e:
        print("EXC", type(e).__name__, e)


a1 = A()
a2 = A()
l1 = [1]
s1 = "xy" * 3
show(lambda: callable(3))
show(lambda: callable("a"))
show(lambda: callable(None))
show(lambda: callable(A))
show(lambda: callable(a1))
show(lambda: callable(B()))
show(lambda: callable(f))
show(lambda: callable(a1.m))
show(lambda: callable(lambda: 1))
show(lambda: callable([1]))
show(lambda: callable(ValueError))
show(lambda: callable(ValueError("x")))
show(lambda: hash(3))
show(lambda: hash(-1))
show(lambda: hash(-2))
show(lambda: hash(True))
show(lambda: hash(0))
show(lambda: hash(2**61))
show(lambda: hash(2**61 - 1))
show(lambda: hash(2**70))
show(lambda: hash(-(2**70)))
show(lambda: hash(1.5))
show(lambda: hash(-0.0))
show(lambda: hash(3.0))
show(lambda: hash(float("inf")))
show(lambda: hash(float("-inf")))
show(lambda: hash(1e300))
show(lambda: hash(None))
show(lambda: hash("abc"))
show(lambda: hash(""))
show(lambda: hash("héllo"))
show(lambda: hash((1, 2, 3)))
show(lambda: hash(()))
show(lambda: hash((1, (2, "a"))))
show(lambda: hash((2**70,)))
show(lambda: hash(frozenset([1, 2, 3])))
show(lambda: hash(b"ab"))
show(lambda: hash([1]))
show(lambda: hash({}))
show(lambda: hash(({},)))
show(lambda: hash(set()))
show(lambda: hash(3) == hash(3.0))
show(lambda: hash("ab") == hash("a" + "b"))
show(lambda: hash(a1) == hash(a1))
show(lambda: hash(a1) == hash(a2))
show(lambda: id(a1) == id(a1))
show(lambda: id(a1) == id(a2))
show(lambda: id(a1) > 0)
show(lambda: id(l1) == id(l1))
show(lambda: id(3) == id(3))
show(lambda: id(None) == id(None))
show(lambda: id(s1) == id(s1))
show(lambda: id(True) == id(True))
show(lambda: id(True) == id(1))
show(lambda: id(f) == id(f))
show(lambda: id(A) == id(A))
show(lambda: id(A) == id(B))
show(lambda: type(id(a1)).__name__)
