class St(set):
    pass


s = St([1, 2])
print(len(s), 2 in s, sorted(s), type(s).__name__, isinstance(s, set), repr(St()), repr(St([5])))
t = s | {7}
print(sorted(t), type(t).__name__, s == {1, 2}, sorted(s & {2}), s - {2})
c = s.copy()
print(sorted(c), bool(s), [x for x in St([3])])


class Fz(frozenset):
    pass


z = Fz([1, 2])
print(len(z), 1 in z, hash(z) == hash(frozenset([1, 2])), type(z).__name__, repr(Fz()), repr(Fz([4])), z | {3})
