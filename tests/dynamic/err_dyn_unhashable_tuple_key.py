# TypeError: unhashable type: 'list' for a tuple that contains a list
d = {}
d[(1, 2)] = 1
print(d)
d[(1, [2])] = 2
print(d)
