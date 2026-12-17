# item 6 (tagged runtime value): dict mixed keys
d = {1: 'int one', 'a': 'str a', (1, 2): 'tuple', None: 'none', 2.5: 'float'}
for k in d:
    print(repr(k), d[k])
print(d[1], d[1.0], d[True], d['a'], d[(1, 2)], d[None], d[2.5])
d[1.0] = 'replaced by float key'
print(len(d), d[1], list(d.keys())[0])
d[True] = 'bool'
print(len(d), d[1])
print(1 in d, 'b' in d, (1, 2) in d, (2, 1) in d, 3 in d)
