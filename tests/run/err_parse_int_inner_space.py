# int('1 2') raises ValueError (exit 1): whitespace is only trimmed at the ends
print(int(' 12 '))
print('before')
print(int('1 2'))
print('not reached')
