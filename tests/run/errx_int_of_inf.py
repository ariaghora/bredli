# int(inf) raises OverflowError in CPython, exit 1
def to_int(x: float) -> int:
    return int(x)


print(to_int(2.5))
print(to_int(-2.5))
print(to_int(float('inf')))
print("unreachable")
