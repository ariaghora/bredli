# Keyword arguments in a class constructor call.
class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y


p = Point(x=1, y=2)
print(p.x)
