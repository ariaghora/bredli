# modulo by a False stored in an int slot raises ZeroDivisionError after earlier output
def md(a: int, b: int) -> int:
    return a % b


z: int = False
print(md(5, True))
print(z)
print(md(5, z))
print('not reached')
