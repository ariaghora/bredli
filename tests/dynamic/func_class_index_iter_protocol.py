# Test __class__ on functions & bound methods, __index__ in range/sequence repetition, and __iter__ on builtin iterables.


class Idx:
    def __init__(self, v):
        self.v = v

    def __index__(self):
        return self.v


def sample_fn(x):
    return x + 1


class Holder:
    def meth(self, x):
        return x * 2


h = Holder()
fn_cls = getattr(sample_fn, "__class__", None)
bm_cls = getattr(h.meth, "__class__", None)
print("fn_cls:", fn_cls is type(sample_fn), fn_cls.__name__)
print("bm_cls:", bm_cls is type(h.meth), bm_cls.__name__)

print("range1:", list(range(Idx(4))))
print("range2:", list(range(Idx(1), Idx(8), Idx(2))))
print("list_mul:", [1, 2] * Idx(3), Idx(2) * [7])
print("tuple_mul:", (3, 4) * Idx(2), Idx(3) * (5,))
print("str_mul:", "ab" * Idx(3), Idx(2) * "xy")
print("bytes_mul:", b"pq" * Idx(2), Idx(3) * b"z")

for name, obj in [
    ("list", [1, 2]),
    ("tuple", (3, 4)),
    ("dict", {"a": 1}),
    ("str", "hi"),
    ("set", {10}),
    ("frozenset", frozenset([20])),
    ("range", range(2)),
    ("bytes", b"ab"),
    ("bytearray", bytearray(b"cd")),
]:
    has_it = hasattr(obj, "__iter__")
    items = list(obj.__iter__())
    print(f"iter_{name}:", has_it, items)
