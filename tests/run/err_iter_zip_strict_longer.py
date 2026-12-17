# ValueError: zip() argument 3 is longer than arguments 1-2
a: list[int] = [1]
print(list(zip(a, a, [2, 3], strict=True)))
