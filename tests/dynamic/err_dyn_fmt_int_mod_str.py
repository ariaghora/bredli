# TypeError: unsupported operand type(s) for %: 'int' and 'str' (the number keeps modulo; only a str on the left formats)
x = 5
x = 'a'
x = 7
print(x % 4)
print(x % 'a%d')
print('unreachable')
