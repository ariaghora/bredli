# expect-error: an assignment expression inside a comprehension is not supported
xs = [1, 2]
ys = [y for x in xs if (y := x) > 0]
print(ys)
