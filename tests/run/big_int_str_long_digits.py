# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
print(int('0000000000000000000000000012'))
print(int('1_000_000_000_000_000_000_000'))
print('after')
