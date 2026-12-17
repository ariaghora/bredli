class Outer:
    class Inner:
        def __init__(self, x):
            self.x = x

        def twice(self):
            return self.x * 2

    def make(self, x):
        return Outer.Inner(x)


print(Outer().make(21).twice())
print(Outer.Inner.__name__, Outer.Inner.__qualname__)
print(type(Outer().make(1)) is Outer.Inner)
