# Division and modulo at the 64-bit extremes (no result out of range)
def fd(a: int, b: int) -> int:
    return a // b


def md(a: int, b: int) -> int:
    return a % b


MAXV: int = 9223372036854775807
MINV: int = -9223372036854775807 - 1
print(fd(MINV, 1), fd(MINV, 2), fd(MINV, -2), fd(MINV, 3), fd(MINV, MAXV), fd(MINV, MINV))
print(fd(MAXV, -1), fd(MAXV, 1), fd(MAXV, 2), fd(MAXV, -2), fd(MAXV, MINV), fd(MAXV, MAXV))
print(md(MINV, -1), md(MINV, 1), md(MINV, 2), md(MINV, -2), md(MINV, 3), md(MINV, -3))
print(md(MINV, MAXV), md(MINV, MINV), md(MAXV, MINV), md(MAXV, MAXV), md(MAXV, -MAXV))
print(md(MAXV, 2), md(MAXV, -2), md(MAXV, 3), md(MAXV, 1000000007), md(MINV, 1000000007))
print(fd(0, MINV), fd(0, MAXV), md(0, MINV), md(0, MAXV))
print(fd(1, MINV), fd(-1, MINV), fd(1, MAXV), fd(-1, MAXV), md(1, MINV), md(-1, MAXV))
print(fd(MAXV, 4611686018427387904), fd(MINV, 4611686018427387904), md(MINV, 4611686018427387904))
q: int = MINV // 10
print(q, (q + 1) * 10 + MINV % 10 - 10 == MINV)
