# getattr / hasattr / setattr / delattr with a class as the first argument (a class name, or a variable that holds the class)
class A:
    x = 1
    name = "a"

    def m(self):
        return self.x

    @classmethod
    def cm(cls):
        return 4

    @staticmethod
    def sm():
        return 5


class B(A):
    y = 2


A.late = 9
k = A


def show(g):
    try:
        print(repr(g()))
    except Exception as e:
        print("EXC", type(e).__name__, e)


show(lambda: getattr(A, "x"))
show(lambda: getattr(A, "nope"))
show(lambda: getattr(A, "nope", None))
show(lambda: getattr(A, "name"))
show(lambda: getattr(A, "late"))
show(lambda: getattr(B, "x"))
show(lambda: getattr(B, "y"))
show(lambda: getattr(A, "y", "d"))
show(lambda: hasattr(A, "x"))
show(lambda: hasattr(A, "m"))
show(lambda: hasattr(A, "zz"))
show(lambda: hasattr(B, "x"))
show(lambda: getattr(A, "cm")())
show(lambda: getattr(A, "sm")())
show(lambda: getattr(A, "m")(A()))
show(lambda: getattr(B, "cm")())
show(lambda: getattr(k, "x"))
show(lambda: getattr(A(), "x"))
print(A.x, B.x, A().m(), B().m())
setattr(A, "x", 5)
print(A.x, B.x, A().m(), B().m())
setattr(B, "x", 7)
print(A.x, B.x, A().m(), B().m())
delattr(B, "x")
print(A.x, B.x, A().m(), B().m())
setattr(k, "z", 3)
print(A.z, hasattr(k, "z"), hasattr(A, "z"), getattr(B, "z", 0))
delattr(A, "z")
print(hasattr(k, "z"))
show(lambda: delattr(A, "z"))
show(lambda: delattr(B, "y"))
show(lambda: delattr(B, "y"))
