# match statement with __match_args__ class patterns.
class Point:
    __match_args__ = ("x", "y")

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y


class Color:
    RED = 1
    GREEN = 2


def lit(v: object) -> str:
    match v:
        case 0:
            return "zero"
        case 1 | 2 | 3:
            return "small"
        case -1:
            return "minus one"
        case 2.5:
            return "float"
        case "hello":
            return "greeting"
        case None:
            return "none"
        case True:
            return "true"
        case [1, 2]:
            return "list12"
        case _:
            return "other"


def seq(v: object) -> str:
    match v:
        case []:
            return "empty"
        case [x]:
            return "one " + str(x)
        case [x, y]:
            return "two " + str(x) + str(y)
        case [first, *rest]:
            return "many " + str(first) + str(rest)
        case _:
            return "not seq"


def star(v: object) -> str:
    match v:
        case (1, *mid, 9):
            return "1..9 " + str(mid)
        case [*_, 0]:
            return "ends 0"
        case a, b, c:
            return "three " + str(a) + str(b) + str(c)
        case _:
            return "no"


def cls(v: object) -> str:
    match v:
        case Point(0, 0):
            return "origin"
        case Point(x, 0):
            return "on x axis " + str(x)
        case Point(x=0, y=y):
            return "on y axis " + str(y)
        case Point(a, b):
            return "point " + str(a) + "," + str(b)
        case int(n):
            return "int " + str(n)
        case str() as s:
            return "str " + s
        case float():
            return "a float"
        case _:
            return "?"


def val(v: int) -> str:
    match v:
        case Color.RED:
            return "red"
        case Color.GREEN:
            return "green"
        case n if n > 100:
            return "big"
        case n:
            return "num " + str(n)


def mapping(v: object) -> str:
    match v:
        case {"kind": "a", "n": n}:
            return "a " + str(n)
        case {"kind": k}:
            return "kind " + str(k)
        case {}:
            return "dict"
        case _:
            return "nodict"


for v in [0, 1, 3, -1, 2.5, "hello", None, True, [1, 2], "x", False, 7]:
    print(lit(v))
for v in [[], [1], [1, 2], [1, 2, 3], (4, 5, 6, 7), "ab", 5]:
    print(seq(v))
for v in [(1, 2, 9), (1, 9), [3, 0], (7, 8, 9), (1,), "abc"]:
    print(star(v))
for v in [Point(0, 0), Point(4, 0), Point(0, 5), Point(2, 3), 12, "s", 1.5, None]:
    print(cls(v))
for n in [1, 2, 500, 7]:
    print(val(n))
for v in [{"kind": "a", "n": 3}, {"kind": "b"}, {"z": 1}, [1]]:
    print(mapping(v))
