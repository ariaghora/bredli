# TypeError: 'int' object is not iterable (the second argument)
def g(a, b):
    return list(zip(a, b))


print(g([1], [2]))
print(g([1], 2))
