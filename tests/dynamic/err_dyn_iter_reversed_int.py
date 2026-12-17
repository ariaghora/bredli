# TypeError: 'int' object is not reversible, in an untyped function
def f(x):
    return list(reversed(x))


print(f([1, 2]), f("ab"))
print(f(5))
