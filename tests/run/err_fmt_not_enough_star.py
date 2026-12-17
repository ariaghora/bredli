# TypeError: not enough arguments for format string (the `*` needs its own argument)
star: str = "%*d"
print(star % (5, 1))
print(star % (5,))
print("unreachable")
