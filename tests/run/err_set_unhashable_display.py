# TypeError: cannot use 'list' as a set element (unhashable type: 'list')
items: list[int] = [1, 2]
s = {1, items}
print(s)
