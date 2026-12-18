# Test reassigned *args/**kwargs parameters, decorated __new__, exec('from math import *'), and ForwardRef.__forward_code__.
import typing


def reassign_star(*args, **kwargs):
    args = list(args)
    args.append(99)
    kwargs = list(sorted(kwargs.items()))
    return args, kwargs


print("star:", reassign_star(1, 2, b=3, a=4))


def passthrough(fn):
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper


class DecoNew:
    @passthrough
    def __new__(cls, x):
        obj = object.__new__(cls)
        obj.val = x * 10
        return obj


dn = DecoNew(7)
print("deco_new:", type(dn).__name__, dn.val)

ns = {}
exec("from math import *\nres = (int(sin(0.0)), int(cos(0.0)), floor(3.7), ceil(3.2), int(sqrt(25.0)))", ns)
print("exec_math:", ns["res"])

fr = typing.ForwardRef("1 + 2")
code = fr.__forward_code__
print("fref_code:", code is not None, eval(code))
