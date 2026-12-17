import _random


class Base(_random.Random):
    def __init__(self, x):
        super().__init__(x)
        self.extra = 5

    def pair(self):
        return self.random(), self.getrandbits(10), self.extra


class Derived(Base):
    def __init__(self):
        Base.__init__(self, 99)

    def seed(self, a=None):
        print('seed called', a)
        super().seed(a)


s = Base(42)
print(s.pair())
s.seed(7)
print(s.random(), _random.Random(7).random())
d = Derived()
print(d.random(), _random.Random(99).random())
d.seed(3)
print(d.getrandbits(20), _random.Random(3).getrandbits(20))
print(s.getstate() == s.getstate(), len(d.getstate()))
