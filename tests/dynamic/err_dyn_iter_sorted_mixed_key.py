# TypeError from incomparable keys
print(sorted([1, 2, 3], key=lambda v: "a" if v == 1 else 2))
