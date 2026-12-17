# int('1__0') raises ValueError (exit 1): only single underscores between digits
print(int('1_0'))
print('before')
print(int('1__0'))
print('not reached')
