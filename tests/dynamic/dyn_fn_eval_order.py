# evaluation order of arguments and prints inside functions called in arguments
def trace(tag, value):
    print("eval", tag)
    return value


def pair(a, b):
    print("pair body", a, b)
    return a + b


r = pair(trace("x", 1), trace("y", 2))
print(r)
r = pair(trace("p", "s"), trace("q", "t"))
print(r)
print(trace("one", 1), trace("two", 2.5), trace("three", "3"))
print(pair(trace("a", 1), pair(trace("b", 2), trace("c", 3))))
