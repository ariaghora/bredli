# TypeError: <lambda>() missing 1 required positional argument: 'b'
ops = {"add": lambda a, b: a + b}
print(ops["add"](1, 2))
print(ops["add"](1))
