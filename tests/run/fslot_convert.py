# str, int, float, bool, abs, min and max on floats that hold ints or floats
def lo(a: float, b: float) -> float:
    return min(a, b)


def hi(a: float, b: float) -> float:
    return max(a, b)


f: float = 3
g: float = 2.5
print(str(f), str(g), int(f), int(g), float(f), float(g))
print(abs(f), abs(g), abs(-f), abs(-g))
print(lo(1, 2.5), lo(2, 1.5), lo(3, 4), lo(1.5, 2.5))
print(hi(1, 2.5), hi(2, 1.5), hi(3, 4), hi(1.5, 2.5))
a: float = 1
b: float = 1.0
print(min(a, b), min(b, a), max(a, b), max(b, a))
print(lo(1, 1.0), lo(1.0, 1), hi(1, 1.0), hi(1.0, 1))
print(min(f, g, 0), max(f, g, 10), min(f, g, 7.5), max(f, g, 1))
print(lo(0, -0.0), lo(-0.0, 0), hi(0, -0.0), hi(-0.0, 0))
print(int(-f), int(-g), int(f) + 1, str(f) + str(g))
print(bool(a), bool(b), bool(f - 3), bool(g - 2.5))
