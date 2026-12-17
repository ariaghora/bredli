# AttributeError: 'Lazy' object has no attribute 'b' (b is only assigned by setup(), which is not called)
class Lazy:
    def __init__(self) -> None:
        self.a = 1

    def setup(self) -> None:
        self.b = 2

    def total(self) -> int:
        return self.a + self.b


l = Lazy()
print(l.a)
print(l.total())
