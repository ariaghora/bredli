# TypeError: format argument 1: * requires int, not float
star: str = "%*d"
print(star % (4, 1))
print(star % (4.0, 1))
print("unreachable")
