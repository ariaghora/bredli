# TypeError: can only concatenate list (not "tuple") to list
xs = [[1], (2,), [3]]
print(xs[0] + xs[2], xs[1] + xs[1])
print(xs[0] + xs[1])
