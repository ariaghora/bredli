# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
d: dict[str, int] = {"a": 4611686018427387904}
print(d)
d["a"] *= 2
print(d)
