# del with a parenthesised tuple of targets.
xs = [1, 2, 3]
del (xs[0], xs[1])
print(xs)
ys = [5, 6, 7, 8]
del [ys[3], ys[0]], ys[0]
print(ys)
