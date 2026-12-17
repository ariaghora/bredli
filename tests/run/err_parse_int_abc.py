# int('abc') raises ValueError (exit 1) after earlier output
print(int('12'), int(' -3 '))
print('before')
print(int('abc'))
print('not reached')
