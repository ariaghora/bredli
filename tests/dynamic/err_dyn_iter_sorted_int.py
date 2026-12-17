# TypeError: 'int' object is not iterable, in an untyped function
def f(x):
    return sorted(x)


print(f([2, 1]))
print(f(4))
