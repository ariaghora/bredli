# TypeError: 'int' object is not subscriptable
def first(x):
    return x[0]


print(first([4, 5]), first("abc"), first((7,)))
print(first(12))
