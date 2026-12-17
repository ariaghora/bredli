# list, tuple, dict, int and float methods called through a Value receiver (a class of the program has a method of every name)
class K:
    def append(self) -> int:
        return 0

    def clear(self) -> int:
        return 0

    def copy(self) -> int:
        return 0

    def count(self) -> int:
        return 0

    def extend(self) -> int:
        return 0

    def index(self) -> int:
        return 0

    def insert(self) -> int:
        return 0

    def pop(self) -> int:
        return 0

    def remove(self) -> int:
        return 0

    def reverse(self) -> int:
        return 0

    def sort(self) -> int:
        return 0

    def get(self) -> int:
        return 0

    def popitem(self) -> int:
        return 0

    def setdefault(self) -> int:
        return 0

    def update(self) -> int:
        return 0

    def fromkeys(self) -> int:
        return 0

    def bit_count(self) -> int:
        return 0

    def bit_length(self) -> int:
        return 0

    def conjugate(self) -> int:
        return 0

    def is_integer(self) -> int:
        return 0

    def as_integer_ratio(self) -> int:
        return 0

    def real(self) -> int:
        return 0

    def imag(self) -> int:
        return 0

    def numerator(self) -> int:
        return 0

    def denominator(self) -> int:
        return 0


L = [[3, 1, 2, 1], [], [5], ['b', 'a', 'c'], [2.5, 1, True, 0], [[2, 1], [1, 5], [1]], [None]]
T = [(1, 2, 1, 'a'), (), ('x',)]
for k in range(len(L)):
    print(k, L[k].count(1), L[k].count('a'), L[k].copy(), L[k].index(L[k][0]) if L[k] else -1)
print(L[0].index(1), L[0].index(1, 2), L[0].index(2, -3), L[0].index(2, 0, 4), L[0].index(1, -100, 100))
L[0].append(9)
L[0].insert(0, 7)
L[0].insert(-1, 8)
L[0].insert(100, 4)
L[0].insert(-100, 0)
print(L[0])
print(L[0].pop(), L[0].pop(0), L[0].pop(-2), L[0])
L[0].remove(1)
print(L[0])
L[0].reverse()
print(L[0])
L[0].extend([1, 2])
L[0].extend((3,))
L[0].extend('ab')
L[0].extend({'k': 1})
print(L[0])
L[0].clear()
print(L[0])
for k in (1, 2, 3, 4, 5):
    L[k].sort()
    print(L[k])
L[3].reverse()
print(L[3], L[3].pop())
L[6].sort()
big = [[5, 3, 8, 1, 9, 2, 7, 4, 6, 0] * 20][0]
ys = [[(i * 37) % 101 for i in range(300)]][0]
zs = [[(i * 7) % 5 for i in range(100)]][0]
ws = [[1.5, 2, True, 0.5, False, 3.0] * 15][0]
vs = [[[i % 4, i] for i in range(80)]][0]
for q in (big, ys, zs, ws, vs):
    q.sort()
    print(q)
for t in T:
    print(t.count(1), t.count('x'), t.index(t[0]) if t else -1)
print(T[0].index(1, 1), T[0].index('a', -2), T[0].index(1, 0, 3))
D = [{'a': 1, 'b': 2}, {}, {1: 'x', 2.5: 'y', None: 'z', (1, 2): 'w'}]
for d in D:
    print(d.get('a'), d.get('zz'), d.get('a', 5), d.get(1, 'dflt'), d.get((1, 2)), d.copy())
D[0].update({'c': 3, 'a': 9})
D[0].update([('d', 4), ['e', 5], 'fg'])
D[0].update()
D[0].update(D[2])
print(D[0])
print(D[0].pop('a'), D[0].pop('zz', 'no'), D[0].pop(None), D[0])
print(D[0].setdefault('b', 5), D[0].setdefault('new', 6), D[0].setdefault('nn'), D[0])
print(D[0].popitem(), D[0].popitem(), D[0])
D[0].clear()
print(D[0], D[0].fromkeys(['a', 'b']), D[0].fromkeys('xy', 0), D[2].fromkeys([0, 1, 2], [1]))
for i in range(40):
    D[1][i] = i * i
for i in range(0, 40, 2):
    D[1].pop(i)
while len(D[1]) > 5:
    D[1].popitem()
D[1]['z'] = 1
print(D[1], D[1].popitem(), D[1].popitem(), D[1])
D[1].update(list(D[1].items()))
D[1].update(D[1].copy())
print(D[1])
N = [5, -5, 0, True, False, 255, -256, 2.5, -0.0, 3.0, 1e300, 0.1, 6.0, 2 ** 62, -2 ** 62, float('inf')]
for n in N[:12] + N[13:15]:
    print(n, n.real, n.imag, n.conjugate(), n.is_integer())
for n in N[:7] + N[13:15]:
    print(n.bit_length(), n.bit_count(), n.numerator, n.denominator, n.as_integer_ratio())
print(N[7].as_integer_ratio(), N[9].as_integer_ratio(), N[11].as_integer_ratio(), N[10].is_integer(), N[15].is_integer(), N[8].as_integer_ratio(), N[-1].real)
