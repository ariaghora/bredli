# min and max return the operand itself, so a bool operand keeps its tag; ties return the first
def lo(a: int, b: int) -> int:
    return min(a, b)


def hi(a: int, b: int) -> int:
    return max(a, b)


def lof(a: float, b: float) -> float:
    return min(a, b)


def hif(a: float, b: float) -> float:
    return max(a, b)


print(min(True, 2), max(True, 2), min(False, 2), max(False, -1))
print(min(False, True), max(False, True), min(True, True), max(False, False))
print(min(True, 0), max(True, 0), min(False, 0), max(False, 0), min(0, False), max(0, False))
a: int = True
b: int = 1
print(min(a, b), min(b, a), max(a, b), max(b, a))
c: int = False
d: int = 0
print(min(c, d), min(d, c), max(c, d), max(d, c))
print(lo(True, 2), lo(2, True), lo(True, 1), lo(1, True), lo(False, 0), lo(0, False))
print(hi(True, 2), hi(2, True), hi(True, 1), hi(1, True), hi(False, 0), hi(0, False))
print(min(3, True, 1), min(3, 1, True), max(0, False, -1), max(-1, False, 0))
print(lof(True, 0.5), lof(False, 0.5), lof(True, 1.0), lof(1.0, True), lof(True, 1), lof(1, True))
print(hif(True, 0.5), hif(False, 0.5), hif(True, 1.0), hif(1.0, True), hif(True, 1), hif(1, True))
f: float = True
g: float = 1.0
print(min(f, g), min(g, f), max(f, g), max(g, f))
print(min(f, g) + 1, max(g, f) + 1)
x: int = min(True, 5)
y: float = max(False, 0.5)
print(x, y)
