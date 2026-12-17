# TypeError: cannot use 'list' as a set element (unhashable type: 'list')
s = set()
s.add(1)
items = [1, 2]
s.add(items)
print('unreachable')
