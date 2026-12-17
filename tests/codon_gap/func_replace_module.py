# codon_gap: replace a module-level function at runtime; an existing caller uses the new one
def price():
    return 10


def total(n):
    return price() * n


print(total(3))


def price():
    return 25


print(total(3))
old = price


def cheap():
    return 1


price = cheap
print(total(3), old())
