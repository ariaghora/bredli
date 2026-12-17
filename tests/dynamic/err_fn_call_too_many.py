# TypeError: inc() takes 1 positional argument but 2 were given (was a compile error before keyword arguments)
def inc(x):
    return x + 1


print(inc(1, 2))
