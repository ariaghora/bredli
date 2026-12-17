vals = [1, 2.5, 'a', [1], (1,), True]
for v in vals:
    w = v
    w += w
    w *= 2
    print(repr(w), type(w).__name__)
