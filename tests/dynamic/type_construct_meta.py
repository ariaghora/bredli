# type(x), the metaclass `type`, the function type and the method type called through a value, with 0, 1, 2, 4, 5 and 7 arguments (a program that can
# reach `type` through a value must not call a value with three arguments: type(name, bases, dict) would create a class at run time)
def run(label, t, args):
    try:
        if len(args) == 0:
            r = t()
        elif len(args) == 1:
            r = t(args[0])
        elif len(args) == 2:
            r = t(args[0], args[1])
        elif len(args) == 4:
            r = t(args[0], args[1], args[2], args[3])
        elif len(args) == 5:
            r = t(args[0], args[1], args[2], args[3], args[4])
        else:
            r = t(args[0], args[1], args[2], args[3], args[4], args[5])
        if r is None or isinstance(r, (int, float, str, list, tuple, dict)):
            print(label, "->", repr(r))
        else:
            print(label, "->", type(r).__name__)
    except Exception as e:
        print(label, "->", type(e).__name__ + ": " + str(e))


def func():
    return 1


def func1(x):
    return x


class Box:
    def meth(self):
        return 1

    def __call__(self):
        return 2


box = Box()
kinds = [type(1), type("a"), type(1.5), type(None), type(int), type(func), type(box.meth)]
for k in kinds:
    run("type(x)(5) " + k.__name__, k, [5])
typ = type(int)
run("type()", typ, [])
run("type(5)", typ, [5])
run("type(box)", typ, [box])
run("type(1, 2)", typ, [1, 2])
run("type 4", typ, [1, 2, 3, 4])
fn = type(func)
run("function()", fn, [])
run("function(1)", fn, [1])
run("function 6", fn, [1, 2, 3, 4, 5, 6])
meth = type(box.meth)
run("method(func, box)", meth, [func, box])
run("method(1)", meth, [1])
run("method(5, box)", meth, [5, box])
run("method(func, None)", meth, [func, None])
print(meth(func1, 7)())
