# TypeError: format argument: %d requires a real number, not str
d: str = "%d"
print(d % 3)
print(d % "3")
print("unreachable")
