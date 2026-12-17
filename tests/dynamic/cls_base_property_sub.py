class P2(property):
    def __init__(self, fget=None, fset=None, fdel=None, doc=None):
        super().__init__(fget, fset, fdel, doc)
        self.extra = 7


class R:
    def __init__(self):
        self._v = 1

    @P2
    def v(self):
        return self._v

    @v.setter
    def v(self, x):
        self._v = x


r = R()
print(r.v)
r.v = 9
print(r.v, type(R.__dict__['v']).__name__, R.__dict__['v'].extra)


class RO(property):
    pass


class S:
    @RO
    def ro(self):
        return 'ro'


s = S()
print(s.ro)
try:
    s.ro = 1
except AttributeError as e:
    print(e)
print(type(S.__dict__['ro']).__name__, type(RO(lambda self: 1)).__name__)
