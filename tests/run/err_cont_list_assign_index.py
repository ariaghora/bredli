# IndexError: list assignment index out of range
xs: list[int] = [1, 2, 3]
xs[2] = 9
print(xs)
i = 3
xs[i] = 1
print(xs)
