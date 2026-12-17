# codon_gap: dicts keep insertion order (CPython guarantees it since 3.7)
d = {}
for k in ['zebra', 'apple', 'mango', 'banana', 'cherry', 'kiwi', 'fig']:
    d[k] = len(k)
print(list(d))
print(list(d.values()))
print(list(d.items())[:3])
del d['mango']
d['mango'] = 0
print(list(d))
n = {}
for i in [30, 10, 20, 5, 100, 1]:
    n[i] = i * i
print(list(n))
print(d)
# stress: 400 pseudo-random int keys, then deletions and re-insertions, checked against a list
order = []
d2 = {}
x = 12345
for _ in range(400):
    x = (x * 1103515245 + 12345) % 2147483648
    k = x % 1000
    if k not in d2:
        order.append(k)
    d2[k] = x
print(len(d2), list(d2) == order)
print(list(d2)[:8])
gone = order[::3]
for k in gone:
    del d2[k]
order = [k for k in order if k not in gone]
print(len(d2), list(d2) == order)
for k in gone[:20]:
    d2[k] = 0
    order.append(k)
print(len(d2), list(d2) == order)
print(list(d2)[-8:])
