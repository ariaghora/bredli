# float('') raises ValueError (exit 1) after earlier output
print(float('1'))
print('before')
print(float(''))
print('not reached')
