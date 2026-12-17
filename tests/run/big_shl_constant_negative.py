# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
print(-1 << 63)
print(-1 << 64)
print('after')
