# operator.index comes from the native _operator core; the rest of operator.py is CPython's own source
import operator


class Idx:
    def __index__(self):
        return 7


print(operator.index(5), operator.index(True), operator.index(10**30), operator.index(Idx()))
for bad in (1.5, "x", None, [1]):
    try:
        operator.index(bad)
    except TypeError as e:
        print(e)
print(operator.add(2, 3), operator.itemgetter(1)([4, 5, 6]), operator.attrgetter("real")(3))
print(sorted([3, 1, 2], key=operator.neg))
