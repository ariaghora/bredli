import _random
r = _random.Random(1)
r.seed(3)
print(r.random())


class A:
    def seed(self, a):
        print("a", a)
