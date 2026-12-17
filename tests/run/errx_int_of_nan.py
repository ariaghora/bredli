# int(nan) raises ValueError in CPython, exit 1
def to_int(x: float) -> int:
    return int(x)


print(to_int(7.9))
print(to_int(float('nan')))
print("unreachable")
