import counter
from counter import make_counter, tick

tick()
tick()
print(counter.total)
c = make_counter(10)
print(c(), c(), counter.total)


def show():
    total = 5
    return total


print(show())
