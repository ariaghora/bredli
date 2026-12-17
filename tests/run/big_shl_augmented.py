# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
x: int = 1
for i in range(70):
    x <<= 1
    if i == 61:
        print(x)
print('after')
