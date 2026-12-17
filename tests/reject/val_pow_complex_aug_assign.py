# expect-error: ** with a Value operand needs
xs = [-8, 0.5]
y = xs[0]
y **= xs[1]
print(y)
