# Test slice.indices(length), dict/update from custom iterables, and divmod with custom __divmod__ returning non-tuple.


class Idx:
    def __init__(self, v):
        self.v = v

    def __index__(self):
        return self.v


print("s1:", slice(1, 5, 2).indices(10))
print("s2:", slice(None, None, -1).indices(5))
print("s3:", slice(-20, 20, 3).indices(7))
print("s4:", slice(10, -10, -2).indices(6))
print("s5:", slice(Idx(1), Idx(-1), Idx(2)).indices(Idx(8)))
print("s6:", slice(None, None, 10**30).indices(5))

for bad_call in [
    lambda: slice(1, 2).indices(-1),
    lambda: slice(1, 2, 0).indices(5),
]:
    try:
        bad_call()
    except ValueError as e:
        print("slice_err:", type(e).__name__, str(e))


class PairIter:
    def __init__(self, items):
        self.items = items

    def __iter__(self):
        for k, v in self.items:
            yield (k, v)


d1 = dict(PairIter([("a", 1), ("b", 2)]))
d1.update(PairIter([("b", 20), ("c", 3)]))
d2 = dict((k, k * k) for k in range(3))
print("d1:", sorted(d1.items()))
print("d2:", sorted(d2.items()))
d3 = dict({("x", 9), ("y", 8)})
print("d3:", sorted(d3.items()))


class CustomPair:
    def __init__(self, q, r):
        self.q = q
        self.r = r

    def __repr__(self):
        return f"CustomPair({self.q}, {self.r})"


class CustomNum:
    def __init__(self, v):
        self.v = v

    def __divmod__(self, other):
        return CustomPair(self.v // other, self.v % other)


res = divmod(CustomNum(17), 5)
print("divmod_custom:", type(res).__name__, repr(res))
print("divmod_int:", divmod(17, 5))
