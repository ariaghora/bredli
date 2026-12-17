# TypeError: format argument: %c requires an integer or a unicode character, not float
c: str = "%c"
print(c % 65)
print(c % 1.5)
print("unreachable")
