# Runtime __match_args__ positional class patterns (inherited, dotted, dynamic, errors).

class BasePoint:
    __match_args__ = ("x", "y")

    def __init__(self, x, y):
        self.x = x
        self.y = y

class SubPoint(BasePoint):
    pass

class Holder:
    class Pair:
        __match_args__ = ("first", "second")

        def __init__(self, first, second):
            self.first = first
            self.second = second

def classify(v):
    match v:
        case SubPoint(0, y):
            return f"sub-yaxis:{y}"
        case SubPoint(x, y):
            return f"sub:{x},{y}"
        case BasePoint(x, y=10):
            return f"base-y10:{x}"
        case BasePoint(x, y):
            return f"base:{x},{y}"
        case Holder.Pair(a, b):
            return f"pair:{a}+{b}"
        case _:
            return "other"

print("ma_attr:", BasePoint.__match_args__, SubPoint.__match_args__)
print("c1:", classify(SubPoint(0, 7)))
print("c2:", classify(SubPoint(3, 4)))
print("c3:", classify(BasePoint(5, 10)))
print("c4:", classify(BasePoint(5, 6)))
print("c5:", classify(Holder.Pair("a", "b")))
print("c6:", classify(99))

def dyn_match(cls, v):
    match v:
        case cls(a):
            return f"one:{a}"
        case _:
            return "none"

print("d1:", dyn_match(int, 123))
print("d2:", dyn_match(str, "hi"))
print("d3:", dyn_match(BasePoint, BasePoint(8, 9)))

class BadArgs:
    __match_args__ = ["x"]

    def __init__(self, x):
        self.x = x

try:
    match BadArgs(1):
        case BadArgs(a):
            print("bad_no_err")
except TypeError:
    print("bad_ma: TypeError")

try:
    match BasePoint(1, 2):
        case BasePoint(a, b, c):
            print("too_many_no_err")
except TypeError:
    print("too_many: TypeError")
