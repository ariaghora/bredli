# 0.5 ** -((1e300)) overflows: OverflowError (exit 1) after earlier output
x: float = 0.5
print('start')
print(x ** ((-1)), x ** -(2.0))
print(x ** -((1e300)))
print('not reached')
