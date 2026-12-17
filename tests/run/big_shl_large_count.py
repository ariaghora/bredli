# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def shl(a: int, n: int) -> int:
    return a << n


print(shl(0, 100))
print(shl(0, 1000))
print(shl(1, 100))
print('after')
