# floor division by a False stored in an int slot raises ZeroDivisionError after earlier output
def fd(a: int, b: int) -> int:
    return a // b


z: int = False
print(fd(5, True))
print(z)
print(fd(5, z))
print('not reached')
