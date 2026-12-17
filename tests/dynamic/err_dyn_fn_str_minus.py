# TypeError: unsupported operand type(s) for -: 'str' and 'int' (after valid calls of other copies)
def sub(a, b):
    return a - b


print(sub(5, 3), sub(2.5, 0.5), sub(True, 1))
print(sub("abc", 1))
