# one field holds values of different types over time
class Box:
    def __init__(self, v):
        self.v = v

    def show(self):
        return type(self.v).__name__ + ":" + repr(self.v)


b = Box(1)
print(b.show())
b.v = "text"
print(b.show())
b.v = 2.5
print(b.show())
b.v = [1, 2]
print(b.show())
b.v = None
print(b.show())
b.v = {"k": (1, 2)}
print(b.show())
c = Box(Box(3))
print(c.v.show(), c.v.v)
