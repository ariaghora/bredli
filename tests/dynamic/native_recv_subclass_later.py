import _random
r = _random.Random(7)
r.seed(11)
print(r.random(), r.getrandbits(40))


class R(_random.Random):
    def seed(self, a=None):
        print("R.seed", a)
        super().seed(a)


x = R(5)
x.seed(9)
print(x.random())
