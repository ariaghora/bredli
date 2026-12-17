# a display of three or more constants is a frozenset constant merged into a new set (CPython), except as the iterable of a for
# statement, where the frozenset constant itself is iterated; a comprehension evaluates its iterable as an ordinary display
for x in {2305843009213693956, (17,), 4611686018427387883, 1280, 2.0, 1072, 1e-5}:
    print(x)
print({x for x in {2305843009213693956, (17,), 4611686018427387883, 1280, 2.0, 1072, 1e-5}})
print([x for x in {2305843009213693956, (17,), 4611686018427387883, 1280, 2.0, 1072, 1e-5}])
print({2305843009213693956, (17,), 4611686018427387883, 1280, 2.0, 1072, 1e-5})
print(frozenset({2305843009213693956, (17,), 4611686018427387883, 1280, 2.0, 1072, 1e-5}))
print(list({2305843009213693956, (17,), 4611686018427387883, 1280, 2.0, 1072, 1e-5}))
s = set()
for x in {8, 16, 24, 32, 40, 48, 56, 64, 72, 80}:
    s.add(x)
print(s)
print({8, 16, 24, 32, 40, 48, 56, 64, 72, 80})
print({1, 2}, {2, 1}, {1, 2, 3}, {3, 2, 1}, {10, 20, 30, 40, 50, 60, 70, 80, 90})
n = 3
print({n, 1, 2, 4, 5, 6, 7, 8}, {8, 7, 6, 5, 4, n, 2, 1})
