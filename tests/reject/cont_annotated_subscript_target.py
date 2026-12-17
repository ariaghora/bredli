# expect-error: annotated assignment to an attribute or a subscript is not supported
xs = [1, 2]
xs[0]: int = 5
print(xs)
