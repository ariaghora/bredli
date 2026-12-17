class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
    def norm2(self) -> int:
        return self.x * self.x + self.y * self.y
    def scale(self, k: int) -> Point:
        return Point(self.x * k, self.y * k)
def area_box(p: Point) -> int:
    return p.x * p.y
def scale_pair(a: int, b: int) -> int:
    return a * b
