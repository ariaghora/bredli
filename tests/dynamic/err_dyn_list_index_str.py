# TypeError: list indices must be integers or slices, not str
xs = [1, 2, 3]
k = ["a", 1][0]
print(xs[1])
print(xs[k])
