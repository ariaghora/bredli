import gc


def churn(n: int) -> int:
    # Allocate enough short-lived objects to trigger minor GCs without retaining them.
    acc = 0
    for i in range(n):
        tmp = [f"junk_{i}_{j}" for j in range(12)]
        d = {tmp[0]: tmp[1], tmp[2]: (i, i + 1)}
        acc += len(d)
    return acc


def make_young_str(tag: str, k: int) -> str:
    return f"{tag}_{k}_" + ("x" * 40)


def make_young_tuple(tag: str, k: int) -> tuple[str, int, str]:
    return (make_young_str(tag, k), k, f"tail_{k}")


# 1. Old small & large dicts receiving young keys and values
small_d: dict[str, object] = {"seed": "v0"}
large_d: dict[str, object] = {f"init_{i}": i for i in range(400)}

# 2. Old small & large lists (including int->boxed promotion)
small_l: list[object] = [1, 2, 3]
large_l: list[object] = [i for i in range(600)]
int_promo_l: list[object] = [i for i in range(50)]

# 3. Old small & large sets
small_s: set[object] = {"seed"}
large_s: set[object] = {f"s_{i}" for i in range(400)}

# 4. Old dynamic instance, obj.__dict__, __class__ swap, function attrs & closure cell
class BaseA:
    def kind(self) -> str:
        return "A"


class BaseB:
    def kind(self) -> str:
        return "B"


class Box:
    pass


old_box = Box()
old_box.a = "old_a"
old_swap = BaseA()

cell_holder: list[object] = []


def make_cell_fns():
    val: object = "initial_cell"

    def getter() -> object:
        return val

    def setter(x: object) -> None:
        nonlocal val
        val = x

    return getter, setter


c_get, c_set = make_cell_fns()


def target_fn(x: object = "d0", y: object = "d1") -> tuple[object, object]:
    return (x, y)


old_ba = bytearray(b"hello")

# Promote all of the above containers to OLD generation
gc.collect()
churn(400)

# Mutate promoted OLD containers with freshly allocated YOUNG objects across multiple churn rounds
for r in range(6):
    yk = make_young_str("dk", r)
    yv = make_young_tuple("dv", r)
    small_d[yk] = yv
    # Write across scattered slots of the >16KB large dict to exercise 64-card large dirty bitmap
    large_d[f"init_{r * 61}"] = make_young_tuple("ld_upd", r)
    large_d[make_young_str("ld_new", r)] = [make_young_str("ld_list", r), r]

    small_l.append(make_young_tuple("sl_app", r))
    small_l.insert(0, make_young_str("sl_ins", r))
    large_l[r * 97] = make_young_tuple("ll_set", r)
    large_l.extend([make_young_str("ll_ext", r)])
    if r == 2:
        int_promo_l.append(make_young_str("promo", r))
        int_promo_l[10] = make_young_tuple("promo_idx", r)

    small_s.add(make_young_tuple("ss", r))
    large_s.add(make_young_tuple("ls", r))

    setattr(old_box, f"dyn_{r}", make_young_tuple("box", r))
    old_box.__dict__[f"dict_{r}"] = make_young_str("boxd", r)

    c_set(make_young_tuple("cell", r))
    def_attr = "__" + "defaults__"
    setattr(target_fn, def_attr, (make_young_str("def0", r), make_young_str("def1", r)))
    setattr(target_fn, f"fa_{r}", make_young_tuple("fattr", r))

    old_ba.extend(f"_chunk_{r}_".encode("ascii") * 64)

    # Trigger minor GCs after mutating old containers with young references
    churn(450)

# Class swap and list splice/reverse/sort on promoted containers
cls_attr = "__" + "class__"
setattr(old_swap, cls_attr, BaseB)
small_l.reverse()
small_l[1:3] = [make_young_str("splice", 99)]
churn(500)

# Verify every single old->young reference survived intact!
print("small_d", len(small_d), small_d[make_young_str("dk", 5)][1])
print("large_d", len(large_d), large_d["init_305"][1], large_d[make_young_str("ld_new", 4)][1])
print("small_l", len(small_l), small_l[1][:9])
print("large_l", len(large_l), large_l[5 * 97][1], large_l[-1][:8])
print("int_promo", len(int_promo_l), int_promo_l[10][1], int_promo_l[-1][:7])
print("small_s", make_young_tuple("ss", 3) in small_s, len(small_s))
print("large_s", make_young_tuple("ls", 5) in large_s, len(large_s))
print("old_box", getattr(old_box, "dyn_5")[1], old_box.__dict__["dict_4"][:6])
print("old_swap", old_swap.kind())
print("cell", c_get()[1])
dyn_fn: object = target_fn
print("fn_def", dyn_fn()[0][:6], getattr(target_fn, "fa_5")[1])
print("old_ba", len(old_ba), old_ba[:5] == b"hello", b"_chunk_5_" in old_ba)

# 5. Weak sbuf string append across minor + major GC
buf = "start"
for i in range(40):
    buf += f"_{i}_" + ("z" * 30)
    if i % 10 == 0:
        churn(200)
gc.collect()
print("sbuf", len(buf), buf[:10], buf[-10:])

# 6. Exact tuple iterators (dict.items, reversed(dict.items), enumerate) surviving churn
items_snap = list(small_d.items())
rev_snap = list(reversed(small_d.items()))
enum_snap = list(enumerate(["p", "q", "r"]))
churn(300)
print("iters", len(items_snap), len(rev_snap), enum_snap)

# 7. Finalizers on cyclic garbage (both young and promoted old)
del_log: list[str] = []


class Node:
    def __init__(self, name: str) -> None:
        self.name = name
        self.peer: object = None

    def __del__(self) -> None:
        del_log.append(self.name)


def make_old_cycle() -> None:
    a = Node("old_a")
    b = Node("old_b")
    a.peer = b
    b.peer = a
    churn(300)


make_old_cycle()
gc.collect()
print("del_count", len(del_log), sorted(del_log))
