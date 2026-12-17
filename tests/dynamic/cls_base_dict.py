class D(dict):
    def __missing__(self, key):
        return key * 2

    def __setitem__(self, k, v):
        super().__setitem__(k, v + 1)


d = D()
d['a'] = 1
print(d['a'], d['zz'], len(d), 'a' in d, list(d), d, type(d).__name__, isinstance(d, dict), isinstance(d, D))
d2 = D({'x': 1})
print(d2, d2 == {'x': 1}, sorted(d2.items()))
print(list(d2.keys()), d2.get('x'), d2.get('q', 7))
for k in d2:
    print(k)
del d2['x']
print(len(d2), bool(d2), bool(d))
d2.update({'k': 3})
print(d2)
print(d2.pop('k'), d2.setdefault('z', 4), d2)


class E(dict):
    pass


e = E(a=1, b=2)
print(e, repr(e), str(e), e.copy(), len(e))
try:
    hash(e)
except TypeError as ex:
    print(ex)
print(E.__mro__[1].__name__, E.__bases__[0].__name__)
print({'a': 1, 'b': 2} == e, e == {'a': 1, 'b': 2}, e != {})
