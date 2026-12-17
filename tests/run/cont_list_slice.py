# list slicing: bounds, negative indices, steps (also negative), clamping, copies
xs: list[int] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
print(xs[2:5], xs[:3], xs[7:], xs[:], xs[-3:], xs[:-3], xs[-5:-2])
print(xs[::2], xs[1::2], xs[::3], xs[8:2:-2], xs[::-1], xs[-1:-4:-1])
print(xs[5:2], xs[100:], xs[:100], xs[-100:3], xs[3:-100], xs[::100])
print(xs[2:8:3], xs[-1::-3], xs[:0:-1], xs[0:0], len(xs[1:9:2]))
ys = xs[:]
ys[0] = 99
print(xs[0], ys[0])
zs = xs[2:4]
zs.append(100)
print(zs, xs[2:5])
n = 3
print(xs[n:n + 4], xs[-n:], xs[:n:2], xs[n::-1])
print(xs[1:5][1:3], xs[::-1][:3])
