class L(list):
    def append(self, x):
        super().append(x * 2)

    def total(self):
        return sum(self)


l = L([1, 2])
l.append(5)
print(l, len(l), l[0], l[-1], l[1:], 2 in l, l.total(), l == [1, 2, 10], type(l).__name__)
l[0] = 7
l += [3]
l.extend([4])
print(l, l.count(7), l.index(2), sorted(l), list(reversed(l)), max(l))
m = l + [9]
print(m, type(m).__name__, l * 2)
for x in l:
    print(x, end=' ')
print()
l.sort()
l.reverse()
print(l, l.pop(), bool(L()), bool(l))
l.insert(0, 100)
l.remove(100)
del l[0]
print(l, isinstance(l, list), isinstance(l, L), isinstance(l, (list, tuple)))
print(len(L()), L() == [], [] == L(), list(l))
print(' '.join(str(v) for v in l))
try:
    hash(l)
except TypeError as e:
    print(e)
