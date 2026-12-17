# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
a = 0
b = 1
for i in range(100):
    if i % 30 == 0:
        print(i, a)
    t = a + b
    a = b
    b = t
print(a)
