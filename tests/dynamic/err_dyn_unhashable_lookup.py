# TypeError: unhashable type: 'dict' on a membership test
d = {1: 2}
print(1 in d)
keys = [{}, 1]
print(keys[1] in d)
print(keys[0] in d)
