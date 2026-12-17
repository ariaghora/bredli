# IndexError raised inside a list comprehension, after the earlier prints
xs: list[int] = [1, 2, 3]
print([x + 1 for x in xs])
print([xs[i + 1] for i in range(len(xs))])
