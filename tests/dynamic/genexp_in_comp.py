def fsum_it(it: object) -> int:
    total = 0
    for x in it:
        total += x
    return total


# Fused consumer (max) wrapping a generator expression passed to a helper function
rows = [[1, 2, 3], [4, 5, 6], [2, 8, 1]]
print("max-genexp:", max(fsum_it((rows[i][j] for i in range(3))) for j in range(3)))

# List comprehension with inner generator expressions (preserving CPython late binding)
gs = [(x + i for i in range(2)) for x in range(3)]
print("late-bind:", [list(g) for g in gs])

# List, set, and dict comprehensions consuming inner generator expressions immediately
print("lc:", [fsum_it((x * y for y in range(1, 4))) for x in range(1, 4)])
print("sc:", sorted({fsum_it((x + y for y in range(2))) for x in range(4)}))
print("dc:", {k: fsum_it((k + i for i in range(3))) for k in range(3)})

# Generator expression inside the FIRST iterable (evaluated in enclosing scope)
print("first-iter:", [v * 10 for v in range(fsum_it((i for i in range(4)))) if v < 3] + [v for v in (i * 2 for i in range(3))])

# Triple-nested comprehension with generator expression at the leaf
print("nested:", [[fsum_it((x + y + z for z in range(2))) for y in range(2)] for x in range(2)])
