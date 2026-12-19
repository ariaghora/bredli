# Differential regression tests for MRO attribute cache invalidation,
# descriptor precedence transitions, and GC safety (no dead class retention).
import gc

def set_a(o, nm: str, v) -> None:
    setattr(o, nm, v)

def del_a(o, nm: str) -> None:
    delattr(o, nm)

# 1. Mutating a base-class method/attribute after repeated subclass lookups
class Grand:
    val = "grand"
    def speak(self) -> str:
        return "grand_speak"

class Base(Grand):
    val = "base"
    def speak(self) -> str:
        return "base_speak"

class Sub(Base):
    pass

s = Sub()
# Warm MRO cache across repeated lookups
r1 = [s.val for _ in range(10)]
r2 = [s.speak() for _ in range(10)]
print("1_before:", r1[-1], r2[-1], Sub.val)

Base.val = "base_v2"
Base.speak = lambda self: "base_speak_v2"
print("1_after_mut:", s.val, s.speak(), Sub.val)

# 2. Deleting a base-class attribute after caching it -> falls through to ancestor, then AttributeError
delattr(Base, "val")
print("2_fallthrough:", s.val, Sub.val)
delattr(Grand, "val")
try:
    _ = s.val
    print("2_missing_inst: FAIL")
except AttributeError:
    print("2_missing_inst: AttributeError")
try:
    _ = Sub.val
    print("2_missing_cls: FAIL")
except AttributeError:
    print("2_missing_cls: AttributeError")

# 3. Dynamically adding and then deleting __set__ / __delete__ on a descriptor class
class DynDescr:
    def __init__(self, tag: str):
        self.tag = tag
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return "descr:" + self.tag

class Holder:
    x = DynDescr("orig")

h = Holder()
h.__dict__["x"] = "inst_val"
# Warm cache while DynDescr is a NON-data descriptor (instance dict wins)
before_set = [h.x for _ in range(8)]
print("3_nondata:", before_set[-1])

# Attach __set__ dynamically -> becomes DATA descriptor (descriptor wins over instance dict!)
def _dset(self, obj, value):
    obj.__dict__["_stored"] = value

set_a(DynDescr, "__set__", _dset)
print("3_after_add_set:", h.x)
h.x = "written"
print("3_after_write:", h.__dict__.get("_stored"))

# Remove __set__ dynamically -> reverts to NON-data descriptor (instance dict wins again!)
del_a(DynDescr, "__set__")
print("3_after_del_set:", h.x)

# Attach __delete__ dynamically -> becomes DATA descriptor again!
def _ddel(self, obj):
    obj.__dict__["_deleted"] = True

set_a(DynDescr, "__delete__", _ddel)
print("3_after_add_delete:", h.x)
delattr(h, "x")
print("3_after_del_call:", h.__dict__.get("_deleted"))

# Remove __delete__ dynamically -> reverts to NON-data descriptor!
del_a(DynDescr, "__delete__")
print("3_after_del_delete:", h.x)

# 4. Shadowing a class attribute on an instance, then deleting the instance attribute
class ShadowBase:
    k = 100

class ShadowSub(ShadowBase):
    pass

sh = ShadowSub()
print("4_class:", sh.k)
sh.k = 200
print("4_shadowed:", sh.k)
delattr(sh, "k")
print("4_unshadowed:", sh.k)
ShadowBase.k = 300
print("4_mutated_base:", sh.k)

# 5. Dynamic classes via type() + __bases__ mutation after caching
D1 = type("D1", (), {"tag": "d1"})
D2 = type("D2", (), {"tag": "d2"})
Child = type("Child", (D1,), {})
ch = Child()
print("5_before_bases:", [ch.tag for _ in range(5)][-1])
set_a(Child, "__bases__", (D2,))
print("5_after_bases:", ch.tag)

# 6. Dynamic __hash__ mutation after caching
class Hashable:
    def __init__(self, n: int):
        self.n = n
    def __hash__(self) -> int:
        return self.n * 10

ho = Hashable(7)
print("6_hash_before:", hash(ho))
set_a(Hashable, "__hash__", lambda self: self.n * 100)
print("6_hash_after:", hash(ho))

# 7. GC safety: creating and dropping dynamic classes/instances in a loop must not be pinned by MRO cache
finalized = [0]

def make_and_touch(i: int) -> None:
    def _del(self):
        finalized[0] += 1
    def _ping(self) -> int:
        return i
    C = type("Temp_" + str(i), (), {"__del__": _del, "ping": _ping, "x": i})
    inst = C()
    _ = inst.ping()
    _ = inst.x
    _ = C.x

for i in range(60):
    make_and_touch(i)
gc.collect()
gc.collect()
print("7_gc_finalized_ok:", finalized[0] >= 50)

# 8. Subclass __slots__ member_descriptor shadowing superclass data descriptor (@property)
class PropBase:
    @property
    def flag(self):
        return "from_base_property"

SlotSub = type("SlotSub", (PropBase,), {"__slots__": ("flag",)})
ss = SlotSub()
ss.flag = "from_slot"
print("8_slot_shadow:", [ss.flag for _ in range(5)][-1])
