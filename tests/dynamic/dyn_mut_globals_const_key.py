def price():
    return 10


def total():
    return price() * 3


print(total())


def cheap():
    return 1


globals()['price'] = cheap
print(total())
rate = 2
globals()['rate'] = 'x'
print(rate)
globals()['rate'] = [1, 2]
print(rate, len(rate))
