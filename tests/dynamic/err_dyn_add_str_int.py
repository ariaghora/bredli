# TypeError: unsupported operand type(s) for +: 'int' and 'str' on values of unknown type
xs = [1, "a"]
print(xs[0], xs[1])
print(xs[1] + xs[1])
print(xs[0] + xs[1])
print("unreachable")
