# TypeError: Point.__init__() missing 1 required positional argument: 'y'
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


print(Point(1, 2).y)
print(Point(1).x)
