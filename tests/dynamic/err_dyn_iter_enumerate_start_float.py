# TypeError: 'float' object cannot be interpreted as an integer
def f(a, s):
    return list(enumerate(a, start=s))


print(f([1, 2], 0), f([1, 2], True))
print(f([1, 2], 1.5))
