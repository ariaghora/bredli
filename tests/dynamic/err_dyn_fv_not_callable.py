# TypeError: 'int' object is not callable
def double(x):
    return x * 2


items = [double, 5]
print(items[0](2))
print(items[1](2))
