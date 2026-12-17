# TypeError: double() takes 1 positional argument but 2 were given (called through a list element)
def double(x):
    return x * 2


fs = [double]
print(fs[0](4))
print(fs[0](1, 2))
