# TypeError: unsupported operand type(s) for +: 'Thing' and 'int'
class Thing:
    pass


t = Thing()
print(type(t).__name__)
print(t + 1)
