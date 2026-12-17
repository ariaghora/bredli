# item 6 (tagged runtime value): mixed dict
d = {'a': 1, 'b': 'x', 'c': [1, 2], 'd': 2.5, 'e': None}
for k in d:
    print(k, repr(d[k]), type(d[k]).__name__)
d['f'] = {'inner': True}
print(len(d), 'f' in d, 'z' in d)
print(list(d.keys()))
vals = list(d.values())
print(len(vals), vals[0], vals[-1])
d['a'] = 'now a string'
print(d['a'])
for k in d.keys():
    print(k, end=' ')
print()
