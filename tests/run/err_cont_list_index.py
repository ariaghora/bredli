# IndexError: list index out of range (positive index), after some output
xs: list[int] = [1, 2, 3]
print(xs[0], xs[2], xs[-3])
i = 3
print("before")
print(xs[i])
print("after")
