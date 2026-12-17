# float('1e') raises ValueError (exit 1): an exponent needs digits
print(float('1e5'))
print('before')
print(float('1e'))
print('not reached')
