# The special method __str__ and str() / print() of an instance.
class Point:
    def __init__(self, x: int) -> None:
        self.x = x

    def __str__(self) -> str:
        return "P" + str(self.x)


print(Point(1))
