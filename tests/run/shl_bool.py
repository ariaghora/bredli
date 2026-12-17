# << on bools: bool is an int
print(True << 3, 1 << True, True << True, False << 5, 5 << False)
x: int = False << 5
y: int = True << 62
print(x, y)
b: bool = True
print(b << 4, 4 << b, -b << 3)
