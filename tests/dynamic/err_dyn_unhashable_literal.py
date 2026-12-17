# TypeError: unhashable type: 'list' in a dict display
print(1)
keys = [2, [1]]
print({keys[0]: 1})
d = {keys[1]: 2}
print(d)
