# sets of mixed element types (int, float, bool, None, tuples, strings): membership, equality, operators
values = {1, 'a', 2.5}
print(len(values), 1 in values, 'a' in values, 2.5 in values, 'b' in values)
mixed = set()
for v in [1, 1.0, True, 0, False, 0.0, None, (1, 2), (1, 2), 'x', 'x', 2.5, -1, -2, (1, (2, 3)), 1 << 62, (1 << 61) - 1, 1 << 61, -(1 << 62), (1 << 61) + 1]:
    mixed.add(v)
print(len(mixed))
print(1 in mixed, 1.0 in mixed, True in mixed, 2 in mixed, (1, (2, 3)) in mixed)
print(sorted(x for x in mixed if isinstance(x, int)))
ints = {v for v in mixed if isinstance(v, int)}
print(ints)
print(ints | {7.5}, ints & {1, 0}, ints - {0}, ints ^ {0, 99})
def f(x):
    return {x, x + 1, x * 2}
print(f(3), f(2.5), f(True))
print(set([1, 2]) == {2, 1}, set() == set(), set([1]) == [1])
items = [3, 1, 2, 3, 1]
print(set(items), set(tuple(items)), set(str(i) for i in items))
print({(i, i % 2) for i in range(6)})
print(set({1: 2, 3: 4}), set({1: 2}.keys()), set({5: 6}.values()))
print(frozenset(set([4, 5])), set(frozenset([6, 7])))
def g(s):
    s.add(len(s))
    return s
print(g({10, 20}), g(set()))
print(sum({1, 2, 3}), min({4, 2, 9}), max({4, 2, 9}), sorted({3, 1, 2}), list({5}))
print(len({1, 2}) + len({3}), bool(set()), bool({0}), not set())
print({x for x in range(5)} == {4, 3, 2, 1, 0})
print(str({1, 2}), repr({'a'}), '%s' % ({1},), f'{ {1, 2} }')
