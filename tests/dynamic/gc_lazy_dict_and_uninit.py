# Differential regression tests for lazy empty dicts, empty tuple singleton,
# lazy instance __dict__, stack/heap call-arg binding (>16 args), rt_alloc_uninit,
# atomic buffers, and 16 KB aligned-page GC collection & finalizers.
import gc


# 1. Lazy empty dict lifecycle & unhashable key TypeError parity
d0: dict = {}
print("1_empty:", len(d0), list(d0), list(d0.keys()), list(d0.values()), list(d0.items()), d0 == {}, d0 != {1: 2})
print("1_get_pop:", d0.get("k"), d0.get("k", 7), d0.pop("k", 9))

def _unhash(flag: bool):
    return [] if flag else 0

bad_key = _unhash(True)

for label, fn in [
    ("in_list", lambda: bad_key in d0),
    ("get_list", lambda: d0.get(bad_key)),
    ("getitem_list", lambda: d0[bad_key]),
    ("pop_nonempty_list", lambda: {1: 2}.pop(bad_key, 0)),
]:
    try:
        fn()
        print("1_err_" + label + ": FAIL")
    except TypeError:
        print("1_err_" + label + ": TypeError")
print("1_pop_empty_unhashable:", d0.pop(bad_key, 0))

try:
    d0.popitem()
    print("1_popitem: FAIL")
except KeyError:
    print("1_popitem: KeyError")

# Insert -> clear -> re-insert (str keys, then int key triggering keykind switch)
d0["a"] = 1
d0["b"] = 2
print("1_filled:", list(d0.items()), d0.copy())
d0.clear()
print("1_cleared:", len(d0), list(d0), "a" in d0)
try:
    _ = bad_key in d0
    print("1_cleared_unhashable: FAIL")
except TypeError:
    print("1_cleared_unhashable: TypeError")
d0["x"] = 10
d0[2] = 20
print("1_reused:", list(d0.items()), d0["x"], d0[2])


# 2. Empty tuple singleton and uninit tuple allocation across sizes 0..10 + GC
t0 = tuple()
t0b = tuple([])
print("2_empty_tuple:", t0 == (), t0b == (), len(t0), t0 + t0b == ())
tuples = []
for n in range(11):
    items = ["s" + str(n) + "_" + str(i) for i in range(n)]
    t = tuple(items)
    t_cat = t + ("tail",)
    tuples.append((t, t_cat))
gc.collect()
gc.collect()
print("2_tuples_ok:", all(len(t) == n and t_cat[-1] == "tail" for n, (t, t_cat) in enumerate(tuples)))
print("2_tuple_sample:", tuples[3][0], tuples[9][1][-2:])


# 3. Lazy obj.__dict__ identity, mutation, clear, and ntab 4 -> 8 -> 16 growth
class Box:
    def __init__(self, v: int):
        self.v = v


b = Box(1)
d_id1 = b.__dict__
d_id2 = b.__dict__
print("3_dict_ident:", id(d_id1) == id(d_id2), d_id1)
d_id1["extra"] = 42
print("3_dict_to_attr:", b.extra, d_id2["extra"])
b.v = 99
print("3_attr_to_dict:", d_id1["v"], sorted(d_id1.items()))
d_id1.clear()
print("3_cleared_obj:", len(b.__dict__), hasattr(b, "v"))
b.reborn = "yes"
print("3_reborn:", b.__dict__)


class ManyAttrs:
    pass


ma = ManyAttrs()
for i in range(18):
    setattr(ma, "a" + str(i), i * i)
gc.collect()
print("3_many_attrs:", [getattr(ma, "a" + str(i)) for i in (0, 3, 7, 17)])


# 4. Call-argument stack buffer (<=16) and heap fallback (>16) across methods, closures, defaults, *args/**kwargs
def sum20(a0=0, a1=1, a2=2, a3=3, a4=4, a5=5, a6=6, a7=7, a8=8, a9=9,
          a10=10, a11=11, a12=12, a13=13, a14=14, a15=15, a16=16, a17=17, a18=18, a19=19):
    return (a0 + a1 + a2 + a3 + a4 + a5 + a6 + a7 + a8 + a9 +
            a10 + a11 + a12 + a13 + a14 + a15 + a16 + a17 + a18 + a19)


def make_adder(bias: int):
    def add(*xs, **kw):
        return bias + sum(xs) + sum(kw.values())
    return add


class Caller:
    def __init__(self, base: int):
        self.base = base

    def combine(self, *xs, scale: int = 1, **kw):
        return self.base + scale * (sum(xs) + sum(kw.values()))


adder = make_adder(100)
c = Caller(5)
kw20 = {"k" + str(i): i for i in range(20)}
print("4_defaults:", sum20(), sum20(10, a19=100))
print("4_closure:", adder(1, 2, 3, x=4, y=5), adder(*range(20), **kw20))
print("4_method:", c.combine(1, 2, 3, scale=2, a=4), c.combine(*range(18), scale=3, **kw20))


# 5. Atomic buffers (bytes, bytearray, int list sort, str) & cycles with __del__ under GC churn
nums = [((i * 37) % 97) for i in range(200)]
nums.sort()
ba = bytearray(b"hello")
ba.extend(b" world" * 100)
finalized = [0]


class Node:
    def __init__(self, tag: int):
        self.tag = tag
        self.peer = None
        self.payload = bytes([tag % 256]) * 256

    def __del__(self):
        finalized[0] += 1


def make_cycles() -> None:
    for i in range(80):
        x = Node(i)
        y = Node(i + 1000)
        x.peer = y
        y.peer = x


make_cycles()
gc.collect()
gc.collect()
print("5_sort_ba:", nums[:5], nums[-5:], len(ba), ba[:11] == bytearray(b"hello world"))
print("5_cycles_del:", finalized[0] >= 140)
