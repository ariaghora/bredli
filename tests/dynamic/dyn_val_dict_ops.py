def make(n):
    d = {}
    for i in range(n):
        if i % 2 == 0:
            d[i] = 'even'
        else:
            d['k' + str(i)] = [i]
    return d


d = make(5)
print(d, len(d))
print(list(d.keys()), list(d.values()))
print(0 in d, 'k1' in d, 'k2' in d)
d[0] = None
del d['k1']
print(d)
for k in d.keys():
    print(repr(k), repr(d[k]))
