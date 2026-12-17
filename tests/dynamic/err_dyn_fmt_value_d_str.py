# TypeError: format argument: %d requires a real number, not str, through a value of unknown type
x = 5
x = 'n=%d'
print(x % 3)
print(x % 'three')
print('unreachable')
