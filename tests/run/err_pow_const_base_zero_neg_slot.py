# 0 ** float-slot exponent holding a negative int raises ZeroDivisionError (exit 1) after earlier output
def pw0(f: float) -> float:
    r: float = 0 ** f
    return r


print(pw0(True))
print(pw0(2))
print(pw0(0))
print(pw0(0.5))
print('before')
print(pw0(-1))
print('not reached')
