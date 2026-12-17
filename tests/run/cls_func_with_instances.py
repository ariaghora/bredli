# functions taking and returning instances, annotated with the class name
class Vec:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def length_squared(self) -> float:
        return self.x * self.x + self.y * self.y


def add(a: Vec, b: Vec) -> Vec:
    return Vec(a.x + b.x, a.y + b.y)


def scale(a: Vec, k: float) -> Vec:
    return Vec(a.x * k, a.y * k)


def show(a: Vec) -> str:
    return "(" + str(a.x) + ", " + str(a.y) + ")"


u = Vec(1.5, 2.0)
v = Vec(0.5, -1.0)
w = add(u, v)
print(show(w), w.length_squared())
print(show(scale(w, 2.0)))
print(show(u), show(v))
