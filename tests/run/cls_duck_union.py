# two classes with the same method names in one list, called through the loop variable
from typing import Union


class Rect:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h

    def area(self) -> int:
        return self.w * self.h

    def name(self) -> str:
        return "rect"


class Square:
    def __init__(self, side: int) -> None:
        self.side = side

    def area(self) -> int:
        return self.side * self.side

    def name(self) -> str:
        return "square"


shapes: list[Union[Rect, Square]] = [Rect(2, 3), Square(4), Rect(1, 1)]
for s in shapes:
    print(s.name(), s.area())
total = 0
for s in shapes:
    total = total + s.area()
print(total)
