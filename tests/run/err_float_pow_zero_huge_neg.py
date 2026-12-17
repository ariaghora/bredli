# 0.0 ** -1e300 raises ZeroDivisionError (exit 1) after earlier output
def inv(x: float) -> float:
    r: float = x ** -1e300
    return r


print(inv(1.0))
print(inv(-1.0))
print(inv(2.0))
print('before')
print(inv(0.0))
print('not reached')
