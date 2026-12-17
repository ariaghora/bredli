# TypeError: list indices must be integers or slices, not float
xs = [10, 20, 30]
f = [1.0, 1][0]
print(xs[True], xs[1])
print(xs[f])
