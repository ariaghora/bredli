# -0.0 ** -(2.0) is a ZeroDivisionError (exit 1) after earlier output
x: float = -0.0
print('start')
print(x ** (-(0.0)), x ** ((3.0)))
print(x ** -(2.0))
print('not reached')
