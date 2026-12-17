# float('abc') raises ValueError (exit 1) after earlier output
print(float('inf'))
print('before')
print(float('abc'))
print('not reached')
