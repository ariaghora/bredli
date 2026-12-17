# functions returned from functions
def double(x):
    return x * 2


def triple(x):
    return x * 3


def pick(name):
    if name == "d":
        return double
    return triple


f = pick("d")
print(f(5), pick("t")(5), pick("d")("ab"))
g = pick("x")
print(g(1.5))
