# frozenset: construction, printing, operators, methods and its nesting as an element
f = frozenset([3, 1, 2])
print(f, len(f), 2 in f)
print(frozenset(), frozenset(range(5)), frozenset({1, 2}))
g = frozenset({2, 3, 4})
print(f | g, f & g, f - g, f ^ g)
print(f.union(g), f.intersection(g), f.difference(g), f.symmetric_difference(g))
print(f <= g, f == frozenset({1, 2, 3}), f != g, f.issubset(frozenset(range(10))))
print(f == {1, 2, 3}, {1, 2, 3} == f, f | {9}, {9} | f)
print(f.copy() == f, frozenset(f) == f)
nested = {frozenset({1, 2}), frozenset({3}), frozenset()}
print(len(nested), frozenset({1, 2}) in nested, frozenset({2, 1}) in nested)
print(sorted(sorted(x) for x in nested))
keys = {frozenset({1, 2}): 'a', frozenset({3}): 'b'}
print(keys[frozenset({2, 1})], keys)

print({(1, 2), (3, 4)}, {(1, 'a'), (2, 'b')} == {(2, 'b'), (1, 'a')})
fs = frozenset([(1, 2), (3, 4), (5, 6)])
print(fs, sorted(fs))
print(repr(f), repr(set()), str({1}))
