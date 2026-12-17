# ValueError: slice step cannot be zero on values of unknown type
xs = ["abc", [1, 2, 3], (1, 2)]
print(xs[0][::2], xs[1][::2], xs[2][::2])
z = [1, 0][1]
print(xs[2][::z])
