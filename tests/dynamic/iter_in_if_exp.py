xs = [1, 2]
for p in (enumerate(xs) if xs else zip(xs, xs)):
    print(p)
