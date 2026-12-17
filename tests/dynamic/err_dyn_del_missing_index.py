# IndexError raised by del xs[i] on a value of unknown type; the first deletions succeed
xs = [[1, 2], "abc"]
del xs[0][1]
print(xs)
i = 5
del xs[0][i]
