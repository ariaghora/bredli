# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
x = 1
for i in range(70):
    if i < 2 or i == 62:
        print(x)
    x *= 2
print(x)
