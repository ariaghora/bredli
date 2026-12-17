# true division by a False stored in a float slot raises ZeroDivisionError after earlier output
def dv(a: float, b: float) -> float:
    return a / b


z: float = False
print(dv(1, True))
print(z)
print(dv(1.5, z))
print('not reached')
