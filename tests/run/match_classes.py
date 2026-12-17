# match statement with class patterns over several classes.
class Shape:
    def __init__(self, name: str) -> None:
        self.name = name


class Circle(Shape):
    __match_args__ = ("name", "r")

    def __init__(self, r: int) -> None:
        super().__init__("circle")
        self.r = r


class Rect(Shape):
    def __init__(self, w: int, h: int) -> None:
        super().__init__("rect")
        self.w = w
        self.h = h

    def area(self, v: object) -> str:
        match v:
            case Rect(w=w, h=h) if w == h:
                return "square " + str(w)
            case Rect(w=w, h=h):
                return "rect " + str(w * h)
            case _:
                return "nope"


def describe(s: Shape) -> str:
    match s:
        case Circle(name, r):
            return name + " " + str(r)
        case Rect(w=w):
            return "rect w=" + str(w)
        case _:
            return "shape"


print(describe(Circle(3)), describe(Rect(2, 4)), describe(Shape("s")))
print(Rect(2, 2).area(Rect(3, 3)), Rect(1, 1).area(Rect(2, 5)), Rect(1, 1).area(3))


def nested(v: object) -> str:
    match v:
        case [x, [y, z]] if x == y:
            return "A" + str(z)
        case [x, [y, *zs]]:
            return "B" + str(zs)
        case (1, 2) | (3, 4):
            return "C"
    return "D"


print(nested([1, [1, 9]]), nested([1, [2, 3, 4]]), nested((3, 4)), nested(7))


def inner(n: int) -> str:
    match n:
        case 1:
            match str(n):
                case "1":
                    return "one"
                case _:
                    return "x"
        case _:
            return "other"


print(inner(1), inner(2))
