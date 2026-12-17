# constant float base 1e200 ** 2.0 overflows: OverflowError (exit 1) after earlier output
print(1e100 ** 2.0)
print(1e200 ** 1.0)
print('before')
print(1e200 ** 2.0)
print('not reached')
