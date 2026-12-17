# Chained comparisons evaluate each operand once and short-circuit
def mid(tag: str, v: int) -> int:
    print('mid', tag)
    return v


print(1 < mid('a', 2) < 3)
print(1 < mid('b', 5) < 3)
print(5 < mid('c', 2) < mid('d', 9))
print(1 < mid('e', 2) < mid('f', 9))
print(mid('g', 1) < mid('h', 2) < mid('i', 3) < mid('j', 4))
print(mid('k', 1) < mid('l', 2) > mid('m', 3) < mid('n', 4))
print(1 == mid('o', 1) == 1, 1 != mid('p', 1) != 2)
print(0 <= mid('q', 0) <= 0, 0 < mid('r', 0) <= 0)


def in_range(lo: int, x: int, hi: int) -> bool:
    return lo <= x < hi


print(in_range(0, 0, 10), in_range(0, 10, 10), in_range(0, 9, 10), in_range(0, -1, 10))
x: int = 5
print(1 < x < 10, 1 < x < 5, 5 <= x <= 5, 10 > x > 1 > 0, 1 < 2 < 3 < 4 < 5, 5 > 4 > 3 > 3)
print(1.5 < 2 < 2.5, 1 < 1.5 < 2, 0.5 < x < 5.5, 1 == 1.0 == True)
print(not 1 < 2 < 3, not 3 < 2 < 1)
if 0 < x < 10:
    print('in')
while x > 0 and 0 < x <= 5:
    x -= 2
print(x)
