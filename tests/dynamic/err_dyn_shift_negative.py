# ValueError: negative shift count on Value operands
xs = [1, -1]
print(xs[0] << 3)
print(xs[0] << xs[1])
