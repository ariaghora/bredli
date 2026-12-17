# ValueError: slice step cannot be zero
xs: list[int] = [1, 2, 3]
print(xs[::1])
z = 0
print(xs[::z])
