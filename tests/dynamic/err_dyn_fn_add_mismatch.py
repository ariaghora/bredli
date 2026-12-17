# TypeError: unsupported operand type(s) for +: 'int' and 'str' (raised inside the copy of add for int, str)
def add(a, b):
    return a + b


print(add(1, 2))
print(add("a", "b"))
print(add(1, "x"))
print("unreachable")
