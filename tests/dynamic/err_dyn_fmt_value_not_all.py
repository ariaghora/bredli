# TypeError: not all arguments converted during string formatting, through a value of unknown type
items = ['%s', 1, 2]
print(items[0] % items[1])
print(items[0] % (items[1], items[2]))
print('unreachable')
