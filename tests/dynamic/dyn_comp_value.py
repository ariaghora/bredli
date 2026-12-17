# comprehensions and generator expressions over values of unknown type, filters with isinstance and truthiness
mixed = [1, "a", 2.5, None, [3], "b", 4, (5,), True, 0]
print([m for m in mixed if isinstance(m, int)])
print([m for m in mixed if isinstance(m, str)], [type(m).__name__ for m in mixed])
print([m for m in mixed if m])
print([repr(m) for m in mixed], sum(m for m in mixed if isinstance(m, int)))
print([[x, x] for x in mixed if isinstance(x, (int, float))])
nested = [[1, "a"], [2.5, None], []]
print([e for row in nested for e in row], [len(row) for row in nested])
print(tuple(m for m in mixed if m is None), list(str(m) for m in mixed[:3]))
