# range.start / .stop / .step on a range held in a Value (a list of Any), also with bounds beyond int64
r = range(1, 10, 2)
x: list = [r, 1]
print(x[0].start, x[0].stop, x[0].step)
y: list = [range(5), range(-3, 3), range(9, 0, -4), 0]
for v in y[:3]:
    print(v.start, v.stop, v.step)
big: list = [range(1 << 70, (1 << 70) + 5), range(-(1 << 80), 3, 1 << 65), range(0, 1 << 100, 1 << 70), 0]
for b in big[:3]:
    print(b.start, b.stop, b.step)
print(big[0].stop - big[0].start, type(x[0].start).__name__, type(big[2].stop).__name__)

