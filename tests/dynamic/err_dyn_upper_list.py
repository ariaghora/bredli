# AttributeError: 'list' object has no attribute 'upper'
xs = ["a", ["b"]]
print(xs[0].upper())
print(xs[1].upper())
