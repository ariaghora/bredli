# float slot holding False: ** -1 raises ZeroDivisionError (exit 1) after earlier output
def inv(x: float) -> float:
    r: float = x ** -1
    return r


print(inv(True))
print(inv(2))
print('before')
print(inv(False))
print('not reached')
