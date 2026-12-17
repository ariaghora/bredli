# TypeError: '<' not supported between instances of 'set' and 'list'
s = {1, 2}
print(s < {1, 2, 3})
print(s < [1, 2, 3])
