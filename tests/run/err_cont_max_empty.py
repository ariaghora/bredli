# ValueError: max() iterable argument is empty (the first print succeeds)
xs: list[int] = [1, 2]
print(max(xs))
xs = xs[:0]
print(max(xs))
