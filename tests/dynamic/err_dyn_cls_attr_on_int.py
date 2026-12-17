# AttributeError: 'int' object has no attribute 'x'
class Point:
    def __init__(self, x):
        self.x = x


items = [Point(1), 5]
print(items[0].x)
print(items[1].x)
