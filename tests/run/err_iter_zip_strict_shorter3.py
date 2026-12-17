# ValueError: zip() argument 3 is shorter than arguments 1-2
a: list[int] = [1, 2]
for p in zip(a, a, [2], strict=True):
    print(p)
