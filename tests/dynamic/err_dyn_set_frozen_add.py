# AttributeError: 'frozenset' object has no attribute 'add'
f = frozenset([1, 2])
print(f)
f.add(3)
print('unreachable')
