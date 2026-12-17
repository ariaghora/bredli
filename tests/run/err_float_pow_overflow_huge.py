# float ** 1e300 overflows: OverflowError (exit 1) after earlier output
def huge(x: float) -> float:
    r: float = x ** 1e300
    return r


print(huge(1.0))
print(huge(0.5))
print(huge(-1.0))
print('before')
x: float = 10.0
print(huge(x))
print('not reached')
