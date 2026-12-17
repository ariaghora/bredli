# expect-error: cannot be interpreted as an integer
xs: list[int] = [1]
print(list(enumerate(xs, "a")))
