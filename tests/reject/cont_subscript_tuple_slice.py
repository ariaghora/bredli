# expect-error: slices inside a tuple subscript are not supported
xs = [[1, 2], [3, 4]]
print(xs[0:1, 0])
