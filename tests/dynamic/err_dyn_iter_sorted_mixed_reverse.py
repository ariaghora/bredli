# TypeError from sorted(reverse=True) of incomparable elements
print(sorted(["b", "a"], reverse=True))
print(sorted(["a", 1, 2], reverse=True))
