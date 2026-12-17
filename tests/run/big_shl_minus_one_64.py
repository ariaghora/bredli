# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def shl(a: int, n: int) -> int:
    return a << n


print(shl(-1, 63))
print(shl(-1, 64))
print('after')
