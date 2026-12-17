# type(x).__name__ of instances and of other values
class Alpha:
    pass


class Beta:
    def __init__(self) -> None:
        self.v = 1


a = Alpha()
b = Beta()
print(type(a).__name__, type(b).__name__)
things = [a, b, 1, "s", 2.5, [1], (1,), {1: 2}, None, True]
for t in things:
    print(type(t).__name__)
print(type(a).__name__ == "Alpha", type(a).__name__ == type(b).__name__)
