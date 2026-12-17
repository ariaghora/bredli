# ValueError: min() iterable argument is empty on a generator expression with a filter that removes everything
xs: list[int] = [1, 2, 3]
print(min(x for x in xs if x > 1))
print(min(x for x in xs if x > 5))
