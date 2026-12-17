# chains of or, and, mixed and/or, with precedence and comparisons
a: int = 0
b: int = 0
c: int = 7
print(a or b or c, a and b and c, a or b and c, a and b or c)
print(c and b or a, c or b and a, (a or b) and c, (c and b) or c)
d: int = 3
print(a or b or c or d, c and d and 1 and 2, c and d and 0 and 2)
print(a < b or b < c and c < d, a == b and b == 0 or False)
print(1 < 2 and 2 < 3 or 3 < 2, 1 > 2 or 2 > 3 or 3 > 2)
e: str = ''
f: str = 'f'
g: str = 'g'
print(e or f or g, f and g, e and f or g, f and e or g, e or e or e)
print(f and g and f and g and e, (e or f) + (f and g))
h: float = 0.0
i: float = 1.5
print(h or i, h and i, i and h, i or h, h or h)
t: bool = True
u: bool = False
print(t and u or t, t or u and u, u or u or t, t and t and u)
print(not u and not u or u, not (t and u) and t)
