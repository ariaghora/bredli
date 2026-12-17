d = {'a': 1}
d.update(c=3)
d.update({'b': 2}, e=5)
d.update([('f', 6)], g=7)
d.update(**{'h': 8})
d.update(a=0, z=26)
print(d)
n: dict[str, int] = {}
n.update(x=1)
n.update(n, y=2)
print(n)
try:
    d.update({}, {}, k=1)
except TypeError as e:
    print(e)
l = [3, 1, 2]
l.sort(key=lambda v: -v)
print(l)
