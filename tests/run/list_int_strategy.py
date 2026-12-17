# Unboxed list[int] strategy: all list operations, builtins, bool promotion, and big-int promotion.
def test_basic_ops() -> None:
    xs: list[int] = []
    for i in range(10):
        xs.append(i * 3 - 5)
    print(xs, len(xs), bool(xs), bool([]))
    print(xs[0], xs[4], xs[-1], xs[-10])
    xs[0] = 100
    xs[-1] = -200
    print(xs)
    del xs[2]
    del xs[-2]
    print(xs)

    # slices: get, set, extended set, del
    ys: list[int] = list(range(12))
    print(ys[2:7], ys[::-1], ys[1:10:2])
    ys[2:5] = [90, 91]
    print(ys)
    ys[1:7:2] = [-1, -2, -3]
    print(ys)
    del ys[0:4:2]
    print(ys)

    # methods: copy, extend (list, tuple, range, self), insert, pop, remove, clear, count, index, reverse, sort
    a: list[int] = [3, 1, 4, 1, 5, 9, 2, 6]
    b: list[int] = a.copy()
    print(b == a, b is a, a.count(1), a.count(99), a.index(1), a.index(1, 2, 5))
    a.insert(0, 77)
    a.insert(-1, 88)
    a.insert(999, 99)
    print(a)
    print(a.pop(), a.pop(0), a.pop(-2), a)
    a.remove(1)
    print(a)
    a.reverse()
    print(a)
    a.sort()
    print(a)
    a.sort(reverse=True)
    print(a)
    a.sort(key=lambda x: -x)
    print(a)
    a.sort(key=lambda x: -x, reverse=True)
    print(a)
    a.clear()
    print(a, len(a), bool(a))

    # extend (self, tuple, range), +, *, +=, *=
    c: list[int] = [1, 2]
    c.extend(c)
    c.extend((3, 4))
    c.extend(range(5, 8))
    print(c)
    d: list[int] = [10, 20] + c
    e: list[int] = [7] * 5
    f: list[int] = [1, 2] * 3
    print(d, e, f, [1, 2] * 0, [1, 2] * -3)
    f += [9, 8]
    f *= 2
    print(f)


def test_comparisons_and_builtins() -> None:
    xs: list[int] = [5, -2, 8, 0, 3, -9, 1]
    ys: list[int] = [5, -2, 8, 0, 3, -9, 1]
    zs: list[int] = [5, -2, 8, 0, 4]
    print(xs == ys, xs != ys, xs == zs, xs < zs, xs <= ys, zs > xs, zs >= xs)
    print(8 in xs, 99 in xs, True in xs, False in xs, 1.0 in xs, (1 << 70) in xs)
    print(sum(xs), min(xs), max(xs), sorted(xs), sorted(xs, reverse=True))
    print(list(reversed(xs)), tuple(xs), (*xs,))
    a, *mid, b = xs
    print(a, mid, b)
    s: int = 0
    for idx, val in enumerate(xs):
        s += idx * val
    print(s)
    pairs: list[int] = []
    for p, q in zip(xs, ys):
        pairs.append(p + q)
    print(pairs)
    # sum overflow to big int from unboxed list[int]
    bigs_sum: list[int] = [1 << 61, 1 << 61, 1 << 61, 1 << 61, 1 << 61]
    print(sum(bigs_sum))


def test_bool_promotion() -> None:
    # bool is a subclass of int, but MUST promote out of unboxed int64 storage so repr/type stay bool!
    xs: list[int] = [1, 2]
    alias: list[int] = xs
    xs.append(True)
    print(repr(xs), repr(alias), type(xs[0]).__name__, type(xs[2]).__name__)

    ys: list[int] = [0, 1, 2]
    ys_alias: list[int] = ys
    ys[1] = False
    print(repr(ys), repr(ys_alias), type(ys[0]).__name__, type(ys[1]).__name__)

    zs: list[int] = [True, 1, False, 0]
    print(repr(zs), type(zs[0]).__name__, type(zs[1]).__name__, type(zs[2]).__name__, type(zs[3]).__name__)
    print(zs.count(1), zs.count(True), zs.index(True), zs.index(0))

    ws: list[int] = [10, 20]
    ws.insert(1, True)
    ws.extend([False])
    ws[0:1] = [False]
    print(repr(ws), [type(v).__name__ for v in ws])


def test_bigint_promotion() -> None:
    huge: int = 1 << 70
    neg_huge: int = -(1 << 70)

    # append promotion + aliasing
    a: list[int] = [1, 2, 3]
    a_alias: list[int] = a
    a.append(huge)
    print(a, a_alias, a == a_alias, sum(a), min(a), max(a))

    # setitem promotion + aliasing
    b: list[int] = [10, 20, 30]
    b_alias: list[int] = b
    b[1] = neg_huge
    print(b, b_alias, sorted(b), huge in b, neg_huge in b)

    # insert / extend / splice / extended slice promotion
    c: list[int] = [1, 2, 3, 4]
    c.insert(1, huge)
    print(c)
    d: list[int] = [1, 2]
    d.extend([3, huge])
    print(d)
    e: list[int] = [1, 2, 3, 4]
    e[1:3] = [neg_huge]
    print(e)
    f: list[int] = [1, 2, 3, 4]
    f[::2] = [huge, neg_huge]
    print(f)
    g: list[int] = [1 << 62, 1 << 62]
    g[0] = g[0] * 4
    print(g, g[0] > g[1])


test_basic_ops()
test_comparisons_and_builtins()
test_bool_promotion()
test_bigint_promotion()
