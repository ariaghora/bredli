# Differential regression tests for Wave 2A V8/PyPy Hidden Classes (Shapes)
# and shape-guarded 4-way inline caches (getattr / setattr / call_method).
import gc


class Box:
    kind = "class_kind"

    def tag(self) -> str:
        return "class_tag"

    def compute(self, n: int) -> int:
        return n * 2


def read_x(o):
    return o.x


def read_y(o):
    return o.y


def write_x(o, v):
    o.x = v


def read_kind(o):
    return o.kind


def call_tag(o):
    return o.tag()


def call_cb(o, v):
    return o.cb(v)


# 1. Dynamic attribute addition order: different orders create distinct shapes,
#    both work at shared polymorphic callsites and preserve exact insertion order.
a = Box()
a.x = 10
a.y = 20

b = Box()
b.y = 200
b.x = 100

for _ in range(8):
    assert read_x(a) == 10
    assert read_y(a) == 20
    assert read_x(b) == 100
    assert read_y(b) == 200
print("1_order:", read_x(a), read_y(a), read_x(b), read_y(b), list(a.__dict__), list(b.__dict__))


# 2. Repeated writes, overwriting existing shape slots, and growing past BiBOP cap steps.
c = Box()
c.a = 1
c.b = 2
c.c = 3
c.d = 4
c.e = 5
c.f = 6
c.g = 7
c.h = 8
c.i = 9
c.j = 10
for k in range(10):
    c.a = k * 10
    c.j = k * 100
print("2_overwrite_grow:", c.a, c.b, c.e, c.h, c.i, c.j)


# 3. Polymorphic callsite (>4 distinct shapes at the same getattr/setattr/method site).
objs = []
for i in range(7):
    o = Box()
    if i >= 1:
        o.p1 = i
    if i >= 2:
        o.p2 = i * 2
    if i >= 3:
        o.p3 = i * 3
    if i >= 4:
        o.p4 = i * 4
    if i >= 5:
        o.p5 = i * 5
    if i >= 6:
        o.p6 = i * 6
    o.x = 1000 + i
    objs.append(o)

poly_reads = []
poly_tags = []
for _ in range(3):
    poly_reads = [read_x(o) for o in objs]
    for idx, o in enumerate(objs):
        write_x(o, 2000 + idx)
    poly_tags = [call_tag(o) for o in objs]
print("3_poly:", poly_reads, [read_x(o) for o in objs], len(poly_tags), poly_tags[0], poly_tags[-1])


# 4. Transition to dict-mode via delattr (after IC warm-up) + failed delattr.
d_obj = Box()
d_obj.x = 42
d_obj.y = 99
for _ in range(6):
    assert read_x(d_obj) == 42
    assert read_y(d_obj) == 99

try:
    delattr(d_obj, "does_not_exist")
    print("4_missing_del: FAIL")
except AttributeError:
    print("4_missing_del: AttributeError")

del d_obj.x
try:
    _ = read_x(d_obj)
    print("4_after_del_x: FAIL")
except AttributeError:
    print("4_after_del_x: AttributeError")
print("4_y_intact:", read_y(d_obj))
write_x(d_obj, 777)
print("4_readd_x:", read_x(d_obj), list(d_obj.__dict__))


# 5. Live __dict__ read / write / delete / replace invalidates warmed shape ICs.
lv = Box()
lv.x = 11
lv.y = 22
for _ in range(6):
    assert read_x(lv) == 11
    assert read_kind(lv) == "class_kind"
    assert call_tag(lv) == "class_tag"

ld = lv.__dict__
ld["x"] = 111
ld["kind"] = "dict_kind"
ld["tag"] = lambda: "dict_tag"
print("5_live_mut:", read_x(lv), read_kind(lv), call_tag(lv))

del ld["kind"]
del ld["tag"]
print("5_live_del:", read_kind(lv), call_tag(lv))

dict_attr = "_" + "_dict__"
setattr(lv, dict_attr, {"x": 555, "y": 666})
print("5_dict_replace:", read_x(lv), read_y(lv), read_kind(lv))

# Empty instance (ob->extra == NULL) warmed on class attr, then mutated via live __dict__.
empty_inst = Box()
for _ in range(6):
    assert read_kind(empty_inst) == "class_kind"
    assert call_tag(empty_inst) == "class_tag"
ed = empty_inst.__dict__
ed["kind"] = "from_empty_dict"
ed["tag"] = lambda: "tag_from_empty_dict"
print("5_empty_live:", read_kind(empty_inst), call_tag(empty_inst))


# 6. Shadowing a class attribute and class method dynamically AFTER IC warm-up,
#    then deleting the shadowing instance attribute to re-expose class attribute/method.
sh = Box()
sh.x = 1
for _ in range(8):
    assert read_kind(sh) == "class_kind"
    assert call_tag(sh) == "class_tag"

sh.kind = "inst_kind"
sh.tag = lambda: "inst_tag"
print("6_shadowed:", read_kind(sh), call_tag(sh))

del sh.kind
del sh.tag
print("6_unshadowed:", read_kind(sh), call_tag(sh))


# 7. Instance callable attribute (RT_CIC_SHAPE_SLOT) warmed, overwritten, then deleted.
cb_obj = Box()
cb_obj.cb = lambda v: v + 1
for _ in range(6):
    assert call_cb(cb_obj, 10) == 11
cb_obj.cb = lambda v: v + 100
print("7_cb_updated:", call_cb(cb_obj, 10))
del cb_obj.cb
try:
    _ = call_cb(cb_obj, 10)
    print("7_cb_deleted: FAIL")
except AttributeError:
    print("7_cb_deleted: AttributeError")


# 8. Exceeding shape depth cap (>64 dynamic attributes -> automatic dict-mode fallback).
deep = Box()
for i in range(80):
    setattr(deep, "k_" + str(i), i * 3)
print("8_deep:", getattr(deep, "k_0"), getattr(deep, "k_32"), getattr(deep, "k_64"), getattr(deep, "k_79"), len(deep.__dict__))
delattr(deep, "k_64")
print("8_deep_del:", hasattr(deep, "k_64"), len(deep.__dict__))


# 9. GC stress under -O2: old-gen instances & shape bags mutated with young-gen objects
#    via both RT_SIC_SHAPE_SET and RT_SIC_SHAPE_ADD (in-place and grow).
survivors = []
for i in range(200):
    o = Box()
    o.x = [i]
    survivors.append(o)
gc.collect()
gc.collect()

# Now mutate old-gen shape bags with fresh young lists/strings (in-place add + overwrite + grow).
for i, o in enumerate(survivors):
    o.y = ["y_" + str(i), i]
    write_x(o, ["x2_" + str(i), i * 2])
    o.z = ("z", i)
    o.w = {"k": i}

# Allocate garbage to trigger minor & major GCs.
for _ in range(40):
    _ = [[j for j in range(50)] for j in range(20)]
gc.collect()
gc.collect()

ok_gc = True
for i, o in enumerate(survivors):
    if read_x(o) != ["x2_" + str(i), i * 2]:
        ok_gc = False
    if o.y != ["y_" + str(i), i]:
        ok_gc = False
    if o.z != ("z", i) or o.w != {"k": i}:
        ok_gc = False
print("9_gc_ok:", ok_gc, len(survivors))
