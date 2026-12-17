# TypeError: cannot use 'list' as a set element (unhashable type: 'list')
s = {1, 2}
probe = [1]
print(1 in s)
print(probe in s)
