# a second def of the same name replaces the first; a caller defined earlier sees it
def price():
    return 10


def total(n):
    return price() * n


print(total(3), price())


def price():
    return 25


print(total(3), price())


def price():
    return 2.5


print(total(2), price())
