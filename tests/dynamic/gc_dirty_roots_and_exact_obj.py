import abc
import gc
import sys
import _thread


def churn(n: int) -> int:
    acc = 0
    for i in range(n):
        tmp = [f"gc_junk_{i}_{j}" for j in range(14)]
        d = {tmp[0]: (tmp[1], i), tmp[2]: [i, i + 1]}
        acc += len(d)
    return acc


def make_young_str(tag: str, k: int) -> str:
    return f"{tag}_{k}_" + ("z" * 48)


# 1. Module globals mutated inside a function after promotion (dirty-tracked module roots)
g_list = []
g_dict = {}
g_obj = None
g_str = ""
g_big = 0
g_aug = [0]
g_dyn_val = None


class BaseItem:
    def __init__(self, a: object, b: object) -> None:
        self.a = a
        self.b = b

    def pair(self) -> tuple[object, object]:
        return (self.a, self.b)


class MixinTag:
    def __init__(self, tag: object) -> None:
        self.tag = tag

    def get_tag(self) -> object:
        return self.tag


class ChildItem(BaseItem, MixinTag):
    def __init__(self, a: object, b: object, c: object, tag: object) -> None:
        self.a = a
        self.b = b
        self.c = c
        self.tag = tag

    def summary(self) -> tuple[object, object, object, object]:
        return (self.a, self.b, self.c, self.tag)


del_log = []


class FinalizableExact:
    def __init__(self, label: str, payload: object) -> None:
        self.label = label
        self.payload = payload

    def __del__(self) -> None:
        del_log.append(self.label)


def mutate_module_globals(r: int) -> None:
    global g_list, g_dict, g_obj, g_str, g_big, g_aug
    g_list = [make_young_str("gl", r), (r, r + 1)]
    g_dict = {make_young_str("gdk", r): make_young_str("gdv", r)}
    g_obj = ChildItem(
        make_young_str("ga", r),
        [r, make_young_str("gb", r)],
        {"k": make_young_str("gc", r)},
        make_young_str("gt", r),
    )
    g_str = make_young_str("gstr", r)
    g_big = (1 << 100) + r * 1234567890123456789
    g_aug += [make_young_str("gaug", r)]


# Promote initial state to OLD generation (major GC)
gc.collect()
churn(450)

# Mutate module globals inside a function, then trigger minor GCs without calling gc.collect() first
for r in range(5):
    mutate_module_globals(r)
    churn(500)
    assert g_list[0] == make_young_str("gl", r)
    assert g_dict[make_young_str("gdk", r)] == make_young_str("gdv", r)
    assert isinstance(g_obj, ChildItem)
    assert g_obj.summary() == (
        make_young_str("ga", r),
        [r, make_young_str("gb", r)],
        {"k": make_young_str("gc", r)},
        make_young_str("gt", r),
    )
    assert g_str == make_young_str("gstr", r)
    assert g_big == (1 << 100) + r * 1234567890123456789
    assert g_aug[-1] == make_young_str("gaug", r)

# Also verify survival across a subsequent major GC
gc.collect()
assert g_list[0] == make_young_str("gl", 4)
assert g_str == make_young_str("gstr", 4)
assert g_big == (1 << 100) + 4 * 1234567890123456789

# 2. globals()[k] = young_obj and setattr(mod, k, young_obj) across minor GC churn
mod_self = sys.modules["__main__"]
for r in range(4):
    globals()["g_dyn_val"] = {"via_globals": make_young_str("glob", r), "n": r}
    globals()[f"g_fresh_key_{r}"] = [make_young_str("gfresh", r), r]
    setattr(mod_self, f"mod_attr_{r}", (make_young_str("modset", r), r))
    churn(500)
    assert g_dyn_val == {"via_globals": make_young_str("glob", r), "n": r}
    assert globals()[f"g_fresh_key_{r}"] == [make_young_str("gfresh", r), r]
    assert getattr(mod_self, f"mod_attr_{r}") == (make_young_str("modset", r), r)

gc.collect()
assert g_dyn_val == {"via_globals": make_young_str("glob", 3), "n": 3}
assert getattr(mod_self, "mod_attr_3") == (make_young_str("modset", 3), 3)

# 3. Exact rt_obj subclasses: old instances mutated with young objects (compiled fields + dynamic attrs + __del__)
old_child = ChildItem("init_a", "init_b", "init_c", "init_t")
old_child.dyn_extra = "init_extra"
old_fin = FinalizableExact("kept_fin", "init_payload")


def spawn_dead_fin(idx: int) -> None:
    tmp = FinalizableExact(f"dead_{idx}", make_young_str("deadp", idx))
    assert tmp.label == f"dead_{idx}"


spawn_dead_fin(1)
gc.collect()
churn(450)

for r in range(5):
    old_child.a = make_young_str("ca", r)
    old_child.b = [make_young_str("cb", r), r]
    old_child.c = {"ck": make_young_str("cc", r)}
    old_child.tag = make_young_str("ct", r)
    old_child.dyn_extra = (make_young_str("cdyn", r), r)
    old_fin.payload = {"p": make_young_str("finp", r)}
    churn(500)
    assert old_child.summary() == (
        make_young_str("ca", r),
        [make_young_str("cb", r), r],
        {"ck": make_young_str("cc", r)},
        make_young_str("ct", r),
    )
    assert old_child.dyn_extra == (make_young_str("cdyn", r), r)
    assert old_fin.payload == {"p": make_young_str("finp", r)}

# 4. IC table holding freshly created dynamic class / function / value across minor GC
def read_ic_attr(obj: object) -> object:
    return obj.cached_val


def call_ic_meth(obj: object, x: int) -> object:
    return obj.compute(x)


held_ic_results = []
for r in range(4):
    val_token = make_young_str("ic_val", r)

    def make_compute(tok: str):
        def _compute(self: object, x: int) -> str:
            return f"{tok}:{x}"
        return _compute

    DynCls = type(
        f"DynIC_{r}",
        (),
        {"cached_val": (val_token, r), "compute": make_compute(val_token)},
    )
    inst = DynCls()
    v1 = read_ic_attr(inst)
    m1 = call_ic_meth(inst, r)
    churn(500)
    v2 = read_ic_attr(inst)
    m2 = call_ic_meth(inst, r + 10)
    assert v1 == (val_token, r) and v2 == (val_token, r)
    assert m1 == f"{val_token}:{r}" and m2 == f"{val_token}:{r + 10}"
    held_ic_results.append((v2, m2))

# 5. Descriptors, ABC, RLock, and eval/exec AST & closures surviving minor + major GC
class DescrHolder(abc.ABC):
    def __init__(self, v: object) -> None:
        self._v = v

    @property
    def val(self) -> object:
        return self._v

    @classmethod
    def make_cls(cls, v: object) -> object:
        return cls(v)

    @staticmethod
    def tag_fn(x: object) -> tuple[str, object]:
        return ("static", x)


dh = DescrHolder.make_cls(make_young_str("dh", 0))
rk = _thread.RLock()
rk.acquire()
ns = {}
exec(
    "def dyn_adder(base):\n"
    "    def inner(x):\n"
    "        return base + ':' + str(x)\n"
    "    return inner\n",
    ns,
)
fn_adder = ns["dyn_adder"](make_young_str("eval_base", 7))
churn(500)
gc.collect()
churn(500)
assert dh.val == make_young_str("dh", 0)
assert DescrHolder.tag_fn(42) == ("static", 42)
assert fn_adder(99) == make_young_str("eval_base", 7) + ":99"
rk.release()

# 6. ABC _abc_data negative-cache invalidation across minor GC churn
class OldABC(abc.ABC):
    pass

class UnrelatedA:
    pass

class RegB:
    pass

gc.collect()
churn(400)
assert not isinstance(UnrelatedA(), OldABC)
OldABC.register(RegB)  # bumps abc_counter -> next negative check allocates a fresh young set in old _abc_data
assert not isinstance(UnrelatedA(), OldABC)
churn(500)
assert not isinstance(UnrelatedA(), OldABC)
assert isinstance(RegB(), OldABC)

print("dirty_roots_ok", len(g_aug), len(held_ic_results), "dead_1" in del_log)
