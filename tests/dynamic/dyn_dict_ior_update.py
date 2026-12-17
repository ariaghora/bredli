# dict |= x is dict.update(x) done in place (an alias sees it), so x may be any iterable of pairs and a non-iterable says so
x = [1, {1: 2}][1]
y = x
x |= {3: 4}
print(x, y)
x |= [(5, 6)]
print(y)
try:
    x |= 1
except TypeError as e:
    print(e)
try:
    x |= [(1, 2, 3)]
except ValueError as e:
    print(e)
print(y)
