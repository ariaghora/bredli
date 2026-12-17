def getx(self):
    return self._x


def setx(self, v):
    print("set", v)
    self._x = v


def make(cls, v):
    return cls(v)


def twice(x):
    return 2 * x


class A:
    x = property(getx, setx)
    ro = property(getx)
    make = classmethod(make)
    twice = staticmethod(twice)

    def __init__(self, v):
        self._x = v


a = A.make(3)
print(a.x, a.ro)
a.x = 9
print(a.x, A.twice(4), a.twice(5))
try:
    del a.x
except AttributeError as e:
    print(e)
try:
    a.ro = 1
except AttributeError as e:
    print(e)
