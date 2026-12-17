# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def fact(n: int) -> int:
    if n <= 1:
        return 1
    return n * fact(n - 1)


print(20, fact(20))
print(21, fact(21))
print("after")
