# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
t = (-9223372036854775807 - 1,)
print(t)
print(-t[0])
