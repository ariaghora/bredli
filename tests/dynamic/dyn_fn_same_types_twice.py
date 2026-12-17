# the same function with the same argument types twice, and with three different combinations
def combine(a, b):
    return [a, b, a == b]


print(combine(1, 2))
print(combine(3, 3))
print(combine("a", "b"))
print(combine("c", "c"))
print(combine(1, "a"))
print(combine(2.5, 2.5))
print(combine(1, 1.0))
print(combine("a", "b"))
print(combine(5, 6))
