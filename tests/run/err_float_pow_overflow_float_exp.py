# float variable ** 2.0 overflows: OverflowError (exit 1) after earlier output
def sq(x: float) -> float:
    r: float = x ** 2.0
    return r


print(sq(1e100))
print(sq(-1e150))
print('before')
print(sq(1e200))
print('not reached')
