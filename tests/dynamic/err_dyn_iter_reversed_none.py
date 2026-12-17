# TypeError: 'NoneType' object is not reversible
def f(x):
    for v in reversed(x):
        print(v)


f((1, 2))
f(None)
