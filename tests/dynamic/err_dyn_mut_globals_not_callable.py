def price():
    return 10


def total():
    return price() * 3


print(total())
globals()['price'] = 5
print(price)
print(total())
