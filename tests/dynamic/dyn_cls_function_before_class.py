# a function that builds instances of a class defined after it, called after both exist
def make(n):
    return Thing(n)


def describe(t):
    return "thing " + str(t.n)


class Thing:
    def __init__(self, n):
        self.n = n


t = make(3)
print(describe(t))
print(describe(make("s")))
print(t.n, type(t).__name__)
