# expect-error: attribute
def f(x):
    return x


f.calls = 0
print(f(1))
