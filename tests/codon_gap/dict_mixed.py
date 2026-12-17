# codon_gap: a dict whose values have different types, and a tuple of mixed types
d = {'a': 1, 'b': 'x', 'c': [1, 2], 'd': 2.5, 'e': None}
for k in d:
    print(k, repr(d[k]), type(d[k]).__name__)
d['f'] = {'inner': True}
print(d['f']['inner'])
t = (1, 'two', 3.0)
print(t, len(t))
