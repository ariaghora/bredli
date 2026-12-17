# ascii mandelbrot, 40 columns by 20 rows, rows built with string concatenation
def escape_time(cr: float, ci: float, limit: int) -> int:
    zr: float = 0.0
    zi: float = 0.0
    for i in range(limit):
        if zr * zr + zi * zi > 4.0:
            return i
        t: float = zr * zr - zi * zi + cr
        zi = 2.0 * zr * zi + ci
        zr = t
    return limit


def shade(n: int, limit: int) -> str:
    if n >= limit:
        return '#'
    if n > 10:
        return '+'
    if n > 4:
        return '.'
    if n > 2:
        return ','
    return ' '


LIMIT: int = 40
inside: int = 0
for row in range(20):
    ci: float = -1.0 + row * 0.1
    line: str = ''
    for col in range(40):
        cr: float = -2.1 + col * 0.075
        n: int = escape_time(cr, ci, LIMIT)
        if n >= LIMIT:
            inside += 1
        line += shade(n, LIMIT)
    print(line)
print('inside points:', inside)
print(escape_time(0.0, 0.0, 100), escape_time(1.0, 1.0, 100), escape_time(-1.0, 0.0, 100))
