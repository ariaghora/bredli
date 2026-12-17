# and/or return one of their operands, for same-typed operands
print(0 or 5, 3 and 4, 0 and 5, 3 or 4, 0 or 0)
print('' or 'x', 'a' and 'b', '' and 'b', 'a' or 'b', '' or '')
print(0.0 or 2.5, 1.5 and 2.5, 0.0 and 2.5, 1.5 or 2.5, -0.0 or 0.0)
print(True and False, False or True, True or False, False and True)
print(False or False, True and True)
print(-1 or 2, -1 and 2, 7 and 0, 7 or 0)
print(' ' or 'x', ' ' and 'y')
print((0 or 5) + 1, (3 and 4) * 2, len('' or 'abc'), len('a' and 'bcd'))
x: int = 0
y: int = 9
print(x or y, x and y, y or x, y and x)
s: str = ''
t: str = 'full'
print(s or t, s and t, t or s, t and s)
z: int = x or y or 100
print(z)
print((x or y) == 9, (x and y) == 0)
r: str = (s or 'default') + '!'
print(r)
