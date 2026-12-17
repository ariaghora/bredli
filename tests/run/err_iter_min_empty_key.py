# ValueError: min() iterable argument is empty (a key does not change it)
xs: list[int] = []
print(max([1, 2], key=lambda v: -v))
print(min(xs, key=lambda v: -v))
