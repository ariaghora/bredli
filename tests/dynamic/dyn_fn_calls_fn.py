# an unannotated function passing its parameters to other unannotated functions
def inc(x):
    return x + 1


def twice_inc(x):
    return inc(inc(x))


def describe(x):
    return str(twice_inc(x)) + " " + type(twice_inc(x)).__name__


print(twice_inc(1), twice_inc(1.5), twice_inc(True))
print(describe(10), describe(0.5))
print(inc(inc(inc(0))), inc(inc(0.5)))
