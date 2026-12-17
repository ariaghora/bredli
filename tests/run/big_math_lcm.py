# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
import math
print("before")
print(math.lcm(4611686018427387904, 3))
