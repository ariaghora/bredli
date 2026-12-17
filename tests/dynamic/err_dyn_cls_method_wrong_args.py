# TypeError: Calc.add() takes 2 positional arguments but 3 were given
class Calc:
    def __init__(self):
        self.total = 0

    def add(self, n):
        self.total += n
        return self.total


c = Calc()
print(c.add(2))
print(c.add(3, 4))
