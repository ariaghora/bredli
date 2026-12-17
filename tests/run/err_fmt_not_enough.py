# TypeError: not enough arguments for format string
two: str = "%s %s"
print(two % (1, 2))
print(two % (1,))
print("unreachable")
