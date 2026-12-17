# float maths: Mandelbrot escape counts over a 360 x 240 grid, plus a float sum printed at the end
def escape(cr: float, ci: float, limit: int) -> int:
    zr: float = 0.0
    zi: float = 0.0
    n: int = 0
    while n < limit and zr * zr + zi * zi <= 4.0:
        t: float = zr * zr - zi * zi + cr
        zi = 2.0 * zr * zi + ci
        zr = t
        n += 1
    return n


total: int = 0
acc: float = 0.0
for y in range(240):
    for x in range(360):
        cr: float = -2.0 + 3.0 * x / 360.0
        ci: float = -1.0 + 2.0 * y / 240.0
        k: int = escape(cr, ci, 500)
        total += k
        acc += k * 0.5
print(total, acc)
