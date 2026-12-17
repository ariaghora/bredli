# IndexError: string index out of range on a value of unknown type
xs = ["abc", [1, 2, 3]]
print(xs[0][2], xs[1][2])
i = 3
print(xs[1][i - 1])
print(xs[0][i])
