# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def pw3(f: float) -> float:
    r: float = 3 ** f
    return r


print(pw3(True))
print(pw3(38))
print(pw3(40))
print('after')
