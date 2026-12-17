# A range held in a Value with a bound beyond int64, or with more than 2**63 - 1 items: every operation matches python3
B = 1 << 100
rs: list = [range(0, B, 7), range(1 << 70, (1 << 70) + 4), range(-(1 << 63), (1 << 63) - 1), range(0, 1 << 63), range(0, (1 << 63) - 1), range(5), range(0, 10, 3), range(1 << 70, 1 << 70), range(-B, B, 1 << 65)]
big = rs[0]
mid = rs[1]
wide = rs[2]
empty = rs[7]
small = rs[5]
print(big.start, big.stop, big.step, mid.start, wide.start, wide.stop, empty.step)
for r in rs:
    print(r)
    print(type(r).__name__, bool(r))
for r in rs:
    try:
        print(len(r))
    except OverflowError as e:
        print("OverflowError", e)
for r in rs:
    for i in [0, 1, -1, 3, 10 ** 40, -(10 ** 40)]:
        try:
            print(r[i])
        except IndexError as e:
            print("IndexError", e)
for r in rs:
    print(r[2:5], r[::-1], r[-3:], r[:3:2], r[3:1], r[:])
print(big[10 ** 30:10 ** 30 + 30:10 ** 28], small[::10 ** 30], small[1:3:10 ** 30], small[-(10 ** 30):10 ** 30], small[10 ** 30:], big[B:], big[:-B])
for r in rs:
    for v in [0, 49, 50, 7 * 10 ** 20, True, -(1 << 63), 1 << 70, (1 << 70) + 2]:
        print(v in r, end=" ")
    print()
print(7.0 in big, 14.0 in big, 3.0 in small, 3.5 in small, 7.0 in mid, "a" in small, None in small)
print(big == range(0, B, 7), big == range(0, B, 8), big == range(0, B + 3, 7), big != range(0, B, 7), mid == mid, mid == small)
print(empty == range(5, 5), range(0, B, -1) == range(0), range(0) == range(0, B, -1))
one = [range(1 << 70, (1 << 70) + 1), range(1 << 70, (1 << 70) + 1, 5), range(3, 4), range(3, 4, 9)]
print(one[0] == one[1], one[2] == one[3], hash(one[0]) == hash(one[1]), hash(one[2]) == hash(one[3]))
print(hash(big) == hash(range(0, B, 7)), hash(empty) == hash(range(0)), hash(big) == hash(range(0, B, 8)))
print(list(mid), list(reversed(mid)), [x for x in mid], sum(mid), max(mid), min(mid), list(zip(big, "abc")), list(enumerate(mid)))
print(next(iter(big)), next(iter(reversed(mid))), type(iter(big)).__name__, type(iter(mid)).__name__, type(iter(small)).__name__)
for r in (big, wide):
    try:
        print(list(r))
    except OverflowError as e:
        print("OverflowError", e)
print(big.count(49), big.count(50), big.index(49), big.index(7 * 10 ** 20), big.index(7.0), big.count(True))
print(small.count(3), small.count(3.0), small.index(3), small.index(3.0), small.count("a"), small.count(None))


class MyInt(int):
    pass


m = MyInt(3)
print(m in small, small.index(m), small.count(m), MyInt(14) in big, big.index(MyInt(14)))
z = 0
fl: list = [1.5, "a", None]


def probe(r, k: int):
    if k == 0:
        return r[fl[0]]
    if k == 1:
        return r[fl[1]]
    if k == 2:
        return r[1:fl[1]]
    if k == 3:
        return r[::z]
    if k == 4:
        return r.count()
    if k == 5:
        return r.count(1, 2)
    if k == 6:
        return r.index()
    if k == 7:
        return r.index(1, 2)
    if k == 8:
        return r.index(50)
    if k == 9:
        return small.index(None)
    if k == 10:
        return small.index(30.0)
    if k == 11:
        return r + r
    if k == 12:
        return r < r
    if k == 13:
        return sorted(r)
    if k == 14:
        return [*r]
    if k == 15:
        return r.start()
    if k == 16:
        return r.nope
    if k == 17:
        acc: list = []
        acc.extend(r)
        return acc
    if k == 18:
        return r.step, r.stop
    if k == 19:
        return r.index(1 << 70)
    return r.count(14)


for r in (big, small):
    for k in range(21):
        try:
            print(k, probe(r, k))
        except Exception as e:
            print(k, type(e).__name__, e)
try:
    zz: list = [range(1, B, z)]
except ValueError as e:
    print("ValueError", e)
rt = type(big)
print(rt(1 << 70, (1 << 70) + 3), rt(5), rt(2, 9, 3), rt(0, B, B), rt(True, 4), rt(MyInt(2), MyInt(5)))
try:
    rt(1.5)
except TypeError as e:
    print("TypeError", e)
try:
    rt(1, 2, 0)
except ValueError as e:
    print("ValueError", e)
try:
    rt()
except TypeError as e:
    print("TypeError", e)
try:
    rt(1, 2, 3, 4)
except TypeError as e:
    print("TypeError", e)
