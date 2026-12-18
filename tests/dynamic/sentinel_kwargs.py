# PEP 661 / CPython 3.15.3 sentinel(name, /, *, repr=None) semantics.
import copy

s1 = sentinel("_UNSPECIFIED")
s2 = sentinel("_UNSPECIFIED", repr="<not specified>")
s3 = sentinel("_UNSPECIFIED", repr=None)

print(repr(s1), str(s1), s1.__name__)
print(repr(s2), str(s2), s2.__name__)
print(repr(s3), str(s3), s3.__name__)
print(s1 == s1, s1 == s2, id(s1) == id(copy.copy(s1)), id(s1) == id(copy.deepcopy(s1)))
print(bool(s1), bool(s2), isinstance(s1, sentinel), type(s1) is sentinel)

for fn in (
    lambda: sentinel(),
    lambda: sentinel("A", "B"),
    lambda: sentinel("A", bad="x"),
    lambda: sentinel(123),
    lambda: sentinel("A", repr=123),
):
    try:
        fn()
        print("UNEXPECTED")
    except TypeError as e:
        print("TypeError", type(e).__name__)
