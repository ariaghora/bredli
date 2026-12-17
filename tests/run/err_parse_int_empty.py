# int('') raises ValueError (exit 1) after earlier output
print(int('1'))
print('before')
print(int(''))
print('not reached')
