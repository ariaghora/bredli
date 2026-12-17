# TypeError: unsupported format string passed to list.__format__
items: list[int] = [1, 2]
print(f"{items}")
print(f"{items:>10}")
print("unreachable")
