# KeyError through a value of unknown type
x = {'a': 1}
x = '%(a)s'
print(x % {'a': 1})
print(x % {'b': 1})
print('unreachable')
