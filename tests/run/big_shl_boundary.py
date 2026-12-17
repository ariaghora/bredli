# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def shl(a: int, n: int) -> int:
    return a << n


print(shl(-2, 62))
print(shl(1, 62))
print(shl(2, 62))
print('after')
