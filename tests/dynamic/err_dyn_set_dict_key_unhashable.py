# TypeError: unhashable type: 'set' (a set as a dict key)
d = {}
d[frozenset({1})] = 1
print(d)
k = {1}
d[k] = 2
print('unreachable')
