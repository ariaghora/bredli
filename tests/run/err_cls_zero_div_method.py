# ZeroDivisionError raised inside a method, after earlier output
class Ratio:
    def __init__(self, a: int, b: int) -> None:
        self.a = a
        self.b = b

    def whole(self) -> int:
        return self.a // self.b


print(Ratio(7, 2).whole())
r = Ratio(1, 1)
r.b = r.b - 1
print(r.a)
print(r.whole())
