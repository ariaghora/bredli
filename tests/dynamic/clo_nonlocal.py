def outer():
    n = 0

    def inc():
        nonlocal n
        n += 1
        return n

    return inc


c1 = outer()
c2 = outer()
print(c1(), c1(), c1(), c2())


def pair():
    total = 0

    def add(k):
        nonlocal total
        total = total + k

    def get():
        return total

    return add, get


add, get = pair()
add(3)
add(4)
print(get())


def late():
    def show():
        return v

    v = 7
    return show


print(late()())


def unbound():
    def show():
        return v

    r = show()
    v = 1
    return r


try:
    unbound()
except NameError as e:
    print(e)
