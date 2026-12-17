# a name rebound to a different function on each pass of a loop
def a(x):
    return x + 1


def b(x):
    return x * 2


def c(x):
    return x - 3


cur = a
acc = 5
for f in [a, b, c, b, a]:
    cur = f
    acc = cur(acc)
    print(acc)
print(acc, cur(acc))
