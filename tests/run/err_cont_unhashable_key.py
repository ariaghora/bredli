# TypeError: unhashable type: 'list' when a list is used as a dict key
d = {(1, 2): 1, "x": 2}
keys = [(1, 2), [1]]
d[keys[0]] = 3
d[keys[1]] = 4
print("unreachable")
