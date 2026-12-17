# a class with __init__, fields, a method that reads them and a method that updates them
class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def total(self) -> int:
        return self.x + self.y

    def shift(self, dx: int, dy: int) -> None:
        self.x = self.x + dx
        self.y = self.y + dy


p = Point(1, 2)
print(p.x, p.y)
print(p.total())
p.shift(10, 20)
print(p.x, p.y, p.total())
