# ValueError: list.index(x): x not in list
xs: list[int] = [1, 2, 3]
print(xs.index(3))
print(xs.index(3, 0, 2))
