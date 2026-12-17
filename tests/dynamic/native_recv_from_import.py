from _random import Random
g = Random(2)
g.seed(4)
print(g.random())
print(Random(9).random())
print(g.getrandbits(33))


class B:
    def random(self):
        return 1

    def getrandbits(self, k):
        return k
