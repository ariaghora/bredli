# TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'
def inc(x):
    return x + 1


print(inc(1), inc(2.5))
print(inc(None))
