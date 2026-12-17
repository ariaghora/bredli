import builtins
from builtins import abs as _abs
import _weakref
from _weakref import ref


class A:
    def __init__(self, v):
        self.v = v


def cb(x):
    return x


a = A(3)
r = ref(a)
print(r() is a, r().v, _abs(-5), _abs(-2.5), builtins.len([1, 2]), builtins.ord('a'), builtins.chr(98), builtins.repr('x'))
r2 = ref(a)
d = {r: 'found'}
print(r == r2, r != r2, d[r2])
r3 = ref(a, cb)
print(r3() is a, r3 == r)
b = A(4)
print(ref(b) == r, ref(b) != r)
try:
    ref(5)
except TypeError as e:
    print(e)
try:
    ref([1])
except TypeError as e:
    print(e)
print(builtins.int('7'), builtins.str(5), builtins.ValueError.__name__, builtins.Ellipsis == ...)
print(_weakref.ref == _weakref.ReferenceType, type(r).__name__)
try:
    builtins.nosuch
except AttributeError as e:
    print(e)
try:
    _abs()
except TypeError as e:
    print(e)
