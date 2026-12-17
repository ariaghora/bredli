# int('0x10') raises ValueError (exit 1): base 10 does not accept a prefix
print(int('10'))
print('before')
print(int('0x10'))
print('not reached')
