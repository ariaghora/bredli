class P(tuple):
    def __new__(cls, a, b):
        return super().__new__(cls, (a, b))

    @property
    def first(self):
        return self[0]


p = P(1, 2)
print(p, p.first, p[1], len(p), p == (1, 2), hash(p) == hash((1, 2)), type(p).__name__, isinstance(p, tuple))
a, b = p
print(a, b, p + (3,), p * 2, 2 in p, list(p), p.count(1), p.index(2))
print({p: 5}[(1, 2)], {(1, 2): 6}[p])


class T(tuple):
    pass


t = T([1, 2, 3])
print(t, len(t), t[1:], T(), sum(t), sorted(t, reverse=True))
