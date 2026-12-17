# every operator and delimiter
x = a + b - c * d / e // f % g ** h
x += 1; x -= 1; x *= 2; x /= 2; x //= 2; x %= 2; x **= 2
x <<= 1; x >>= 1; x &= 1; x |= 1; x ^= 1; x @= y
y = ~a & b | c ^ d << 1 >> 2
z = a < b <= c > d >= e == f != g
w = (n := 5)
t = a if b else c
print(*args, **kw)
lst[1:2, ::3]
a.b.c = 1
u = a @ b


def h(a: int, /, b: int, *, c: int = 1) -> int: ...


r = ...
q = a if not b else c and d or e
k = a is b is not c in d not in e
