# super() and special methods in an inheritance chain.
class Shape:
    count = 0

    def __init__(self, name: str) -> None:
        self.name = name
        Shape.count += 1

    def area(self) -> float:
        return 0.0

    def __str__(self) -> str:
        return self.name + "(" + str(self.area()) + ")"

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Shape):
            return NotImplemented
        return self.area() < other.area()

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Shape) and self.area() == other.area()

    def __hash__(self) -> int:
        return 1


class Rect(Shape):
    def __init__(self, w: float, h: float) -> None:
        super().__init__("rect")
        self.w = w
        self.h = h

    def area(self) -> float:
        return self.w * self.h


class Square(Rect):
    def __init__(self, s: float) -> None:
        super().__init__(s, s)
        self.name = "square"


shapes = [Rect(2.0, 3.0), Square(2.0), Shape("blob"), Square(3.0)]
print([str(s) for s in shapes])
print(sorted(shapes)[0], max(shapes))
print(shapes[1] == Rect(1.0, 4.0), shapes[1] == shapes[3], Shape.count)
print(isinstance(shapes[1], Rect), type(shapes[1]) is Rect, type(shapes[1]) is Square, len({shapes[0], shapes[1]}))
