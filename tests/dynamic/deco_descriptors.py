class Util:
    scale = 3

    @staticmethod
    def double(x):
        return x * 2

    @classmethod
    def make(cls, v):
        return cls(v)

    @classmethod
    def name(cls):
        return cls.__name__

    def __init__(self, v=0):
        self._v = v

    @property
    def value(self):
        return self._v

    @value.setter
    def value(self, v):
        print("set", v)
        self._v = v

    @value.deleter
    def value(self):
        print("del")
        self._v = None

    @property
    def ro(self):
        return self._v * 2


class Sub(Util):
    pass


u = Util(4)
print(Util.double(2), u.double(3))
print(Util.make(7).value, Sub.make(8).value, Sub.name(), u.name())
print(type(Sub.make(1)).__name__)
u.value = 10
print(u.value, u.ro)
del u.value
print(u.value)
try:
    u.ro = 3
except AttributeError as e:
    print(e)
try:
    del u.ro
except AttributeError as e:
    print(e)
