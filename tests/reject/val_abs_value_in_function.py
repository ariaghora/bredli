# expect-error: abs() is only supported for int, float and bool
def f(x):
    return abs(x)
xs = [-4, 2.5]
print(f(xs[0]))
