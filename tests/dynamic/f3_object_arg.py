# object as the type argument of isinstance and issubclass
class A:
    pass


class B(A):
    pass


def show(g):
    try:
        print(repr(g()))
    except Exception as e:
        print("EXC", type(e).__name__, e)


b = B()
vals = [3, "s", None, [1], A, b, 2.5, True]
show(lambda: isinstance(3, object))
show(lambda: isinstance(b, object))
show(lambda: isinstance(A, object))
show(lambda: isinstance(None, object))
show(lambda: isinstance(vals[0], object))
show(lambda: isinstance(b, (int, object)))
show(lambda: isinstance(b, (A, int)))
show(lambda: issubclass(B, object))
show(lambda: issubclass(A, object))
show(lambda: issubclass(int, object))
show(lambda: issubclass(ValueError, object))
show(lambda: issubclass(vals[4], object))
show(lambda: issubclass(3, object))
show(lambda: issubclass(b, object))
issubclass(B, object)
for v in vals:
    print(isinstance(v, object))
if isinstance(b, object):
    print("yes")
else:
    print("no")
