# TypeError: format argument: %x requires an integer, not float
x: str = "%x"
print(x % 255)
print(x % 1.5)
print("unreachable")
