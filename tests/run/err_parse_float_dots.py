# float('1.2.3') raises ValueError (exit 1) after earlier output
print(float('1.2'))
print('before')
print(float('1.2.3'))
print('not reached')
