# methods with unannotated parameters called with several argument types
class Joiner:
    def __init__(self, sep):
        self.sep = sep

    def join2(self, a, b):
        return str(a) + self.sep + str(b)

    def plus(self, a, b):
        return a + b


j = Joiner("-")
print(j.join2(1, 2))
print(j.join2("a", 2.5))
print(j.join2([1], None))
print(j.plus(1, 2), j.plus(1.5, 2), j.plus("x", "y"), j.plus([1], [2]))
k = Joiner(3)
print(k.plus(k.sep, 4))
