# Dynamic list[int] strategy tests: in-place promotion on str/float/None/bool/big-int,
# aliasing across typed and untyped functions, re-entrant mutation during iteration & __eq__,
# and list subclasses.

def untyped_append(lst, v):
    lst.append(v)


def untyped_set(lst, i, v):
    lst[i] = v


def typed_sum(xs: list[int]) -> int:
    total = 0
    for x in xs:
        total += x
    return total


def test_aliasing_and_promotion():
    for bad in ("hello", 3.5, None, True, False, 1 << 70, (1, 2), [9]):
        xs: list[int] = [1, 2, 3]
        ys = xs
        assert typed_sum(xs) == 6
        untyped_append(ys, bad)
        print(repr(xs), repr(ys), xs == ys, len(xs), type(xs[0]).__name__, type(xs[-1]).__name__)

        p: list[int] = [10, 20, 30]
        q = p
        untyped_set(q, 1, bad)
        print(repr(p), repr(q), type(p[0]).__name__, type(p[1]).__name__)


def test_reentrant_iteration():
    # Mutating and promoting an unboxed list[int] mid-iteration
    xs: list[int] = [1, 2, 3]
    seen = []
    for x in xs:
        seen.append((type(x).__name__, x))
        if x == 2:
            xs.append(True)
            xs.append("boom")
            xs.append(1 << 70)
    print(seen)
    print(repr(xs))


def test_reentrant_eq():
    # Custom __eq__ that promotes the list mid-search (in, count, index, remove, ==, <)
    class Mutator:
        def __init__(self, target, val):
            self.target = target
            self.val = val
            self.fired = False

        def __eq__(self, other):
            if not self.fired:
                self.fired = True
                self.target.append(self.val)
            return other == 3

    xs: list[int] = [1, 2, 3, 4]
    m = Mutator(xs, "promoted")
    print(m in xs, repr(xs))

    ys: list[int] = [1, 2, 3, 4]
    m2 = Mutator(ys, True)
    print(ys.count(m2), repr(ys), type(ys[-1]).__name__)

    zs: list[int] = [1, 2, 3, 4]
    m3 = Mutator(zs, 1 << 70)
    zs.remove(m3)
    print(repr(zs))


class IntSub(list):
    def tag(self):
        return f"IntSub({len(self)})"


def test_list_subclass():
    s = IntSub([3, 1, 2])
    alias = s
    s.append(4)
    s.extend([5, 0])
    print(s, s.tag(), sum(s), min(s), max(s), 4 in s, s == [3, 1, 2, 4, 5, 0])
    s.sort()
    s.reverse()
    print(s, s[1:4], s.pop())
    s += [9, 8]
    s = s.__imul__(2)
    print(s, s * 2)
    # In-place promotion of list subclass on bool, big int, and str
    s.append(True)
    print(repr(s), repr(alias), type(s[-1]).__name__, isinstance(s, IntSub), isinstance(s, list))
    s[0] = 1 << 70
    s.insert(1, "x")
    print(repr(s), repr(alias), type(s[0]).__name__, type(s[1]).__name__)


test_aliasing_and_promotion()
test_reentrant_iteration()
test_reentrant_eq()
test_list_subclass()
