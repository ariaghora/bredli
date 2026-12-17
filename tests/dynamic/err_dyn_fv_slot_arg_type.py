# TypeError: unsupported operand type(s) for +: 'int' and 'str' (after the slot is replaced)
def add(a, b):
    return a + b


def total(x, y):
    return add(x, y)


print(total(1, 2))
add = lambda a, b: a + "-" + b
print(total("x", "y"))
print(total(1, 2))
