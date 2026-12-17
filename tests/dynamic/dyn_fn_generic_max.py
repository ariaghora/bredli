# a generic two-argument maximum for ints, floats, strs, mixed numbers and tuples
def best(a, b):
    if a > b:
        return a
    return b


print(best(1, 2), best(2.5, 1.5), best("b", "a"), best(1, 2.5), best(3, 2.5), best((1, 2), (1, 3)))
print(best(True, 0), best([1, 2], [1]))
print(best(best(1, 5), best(4, 3)))
