# TypeError: not all arguments converted during string formatting (required 1, got 2)
one: str = "%d"
two: str = "%s %s"
print(one % 1)
print(two % (1, 2))
print(one % (1, 2))
print("unreachable")
