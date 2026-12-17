# IndexError on del xs[i] with an index out of range
xs: list[int] = [1, 2, 3]
del xs[2]
print(xs)
i = 2
del xs[i]
print(xs)
