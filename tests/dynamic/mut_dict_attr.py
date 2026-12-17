class Point:
    def __init__(self) -> None:
        self.x = 1
        self.y = 2


p = Point()
p.z = 3
print(len(p.__dict__))
