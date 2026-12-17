# 0.0 ** ((-1)) is a ZeroDivisionError (exit 1) after earlier output
x: float = 0.0
print('start')
print(x ** ((2.0)), x ** ((1)))
print(x ** ((-1)))
print('not reached')
