# Comparison results combined with and/or/not and conditional expressions
def sign(n: int) -> int:
    return 1 if n > 0 else (-1 if n < 0 else 0)


def clamp(n: int, lo: int, hi: int) -> int:
    return lo if n < lo else hi if n > hi else n


print(sign(5), sign(-5), sign(0), clamp(5, 0, 3), clamp(-5, 0, 3), clamp(2, 0, 3))
print(1 < 2 and 2 < 3, 1 < 2 and 3 < 2, 3 < 2 or 2 < 3, 3 < 2 or 3 < 2)
print(not 1 < 2, not (1 < 2 and 2 < 1), (1 < 2) == (2 < 3), (1 < 2) != (2 < 1))
s1: str = 'abc'
s2: str = 'abd'
print('a' < 'b', 'a' == 'a', s1 != s2, 'b' >= 'a' and 'b' <= 'b')
print(max(3, 7) > min(3, 7), abs(-3) == 3, min(2, 2) == max(2, 2))
print(1 if 1 < 2 else 0, 'yes' if 3 > 4 else 'no', 1.5 if 1 == 1.0 else 2.5)
