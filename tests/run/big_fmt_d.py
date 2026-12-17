# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
big: float = 1e18
print("%d" % big)
big *= 100.0
print("%d" % big)
print("unreachable")
