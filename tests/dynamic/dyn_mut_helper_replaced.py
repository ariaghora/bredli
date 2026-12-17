class Calc:
    def __init__(self, x):
        self.x = x

    def helper(self):
        return self.x + 1

    def run(self):
        return self.helper() * 10


c = Calc(4)
print(c.run())


def helper2(self):
    return self.x - 1


Calc.helper = helper2
print(c.run(), Calc(1).run())
c.helper = lambda: 100
print(c.run())
