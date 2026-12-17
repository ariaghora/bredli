# AttributeError: 'int' object has no attribute 'append' (a method call on a value that is not a list)
xs = [[1], 5]
xs[0].append(2)
print(xs)
xs[1].append(2)
