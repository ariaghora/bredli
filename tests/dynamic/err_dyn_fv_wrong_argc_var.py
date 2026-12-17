# TypeError: double() takes 1 positional argument but 2 were given (called through a variable)
def double(x):
    return x * 2


f = double
print(f(4))
print(f(1, 2))
