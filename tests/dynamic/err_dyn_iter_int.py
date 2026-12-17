# TypeError: 'int' object is not iterable
xs = [[1, 2], 5]
for e in xs[0]:
    print(e)
for e in xs[1]:
    print(e)
