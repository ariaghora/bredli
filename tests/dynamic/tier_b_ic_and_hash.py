import gc


# 1. Polymorphic attribute load & method call ICs (6 subclasses > 4-slot IC)
class Base:
    tag = "base"
    kind_num = 0
    _box = object()

    def __init__(self, v):
        self.v = v

    @property
    def doubled(self):
        return self.v * 2

    def compute(self, x, y=1):
        return self.v + x + y

    @classmethod
    def who(cls, prefix):
        return prefix + ":" + cls.tag

    @staticmethod
    def add2(a, b):
        return a + b


def make_closure_prop(factor):
    def getter(self):
        return self.v * factor
    return property(getter)


Base.scaled = make_closure_prop(3)


class S1(Base):
    tag = "s1"
    kind_num = 1


class S2(Base):
    tag = "s2"
    kind_num = 2


class S3(Base):
    tag = "s3"
    kind_num = 3


class S4(Base):
    tag = "s4"
    kind_num = 4


class S5(Base):
    tag = "s5"
    kind_num = 5


def read_all(objs):
    out = []
    for o in objs:
        out.append((o.v, o.tag, o.kind_num, o.doubled, o.scaled, o.compute(10), o.compute(10, 5), o.who("p"), o.add2(2, 3), o._box is Base._box))
    return out


objs = [Base(1), S1(2), S2(3), S3(4), S4(5), S5(6)]
print("poly1:", read_all(objs))
print("poly2:", read_all(objs))

# 2. Class-receiver attribute & method ICs + monkeypatching invalidation
def read_cls(cs):
    return [(c.tag, c.kind_num, c.who("c"), c.add2(4, 5), c._box is Base._box) for c in cs]


clss = [Base, S1, S2, S3, S4, S5]
print("cls1:", read_cls(clss))
S2.tag = "s2_patched"
Base.kind_num = 99
Base.add2 = staticmethod(lambda a, b: a * b)
Base.scaled = make_closure_prop(10)
print("cls2:", read_cls(clss))
print("poly3:", read_all(objs))

# 3. Instance attribute shadowing & delattr restoration
o1 = S1(7)
def call_m(o):
    return (o.tag, o.compute(1, 2), o.who("w"), o.add2(3, 4))


print("shadow0:", call_m(o1))
print("shadow1:", call_m(o1))
o1.tag = "inst_tag"
o1.compute = lambda x, y=0: 1000 + x + y
o1.who = lambda p: "inst_" + p
o1.add2 = lambda a, b: 999
print("shadow2:", call_m(o1))
delattr(o1, "tag")
delattr(o1, "compute")
delattr(o1, "who")
delattr(o1, "add2")
print("shadow3:", call_m(o1))

# 4. Dynamic monkeypatching of __getattribute__, __getattr__, __setattr__, and data descriptors
class DynBase:
    def __init__(self, x):
        self.x = x


class DynSub(DynBase):
    pass


def get_x(o):
    return o.x


def set_x(o, val):
    o.x = val


d = DynSub(10)
print("dyn0:", get_x(d))
set_x(d, 20)
print("dyn1:", get_x(d))

# Monkeypatch data descriptor onto base after IC warm-up
log = []
def _get_x(self):
    return self.__dict__["x"] + 100
def _set_x(self, val):
    log.append(val)
    self.__dict__["x"] = val * 2
DynBase.x = property(_get_x, _set_x)
print("dyn2:", get_x(d))
set_x(d, 7)
print("dyn3:", get_x(d), log)
del DynBase.x
print("dyn4:", get_x(d))

# Monkeypatch __setattr__ onto base after IC warm-up
dunder_sa = "__" + "setattr__"
dunder_ga = "__" + "getattribute__"
dunder_g = "__" + "getattr__"
sa_log = []
def custom_sa(self, name, val):
    sa_log.append((name, val))
    getattr(object, dunder_sa)(self, name, val + 1)
setattr(DynBase, dunder_sa, custom_sa)
set_x(d, 50)
print("dyn5:", get_x(d), sa_log)
delattr(DynBase, dunder_sa)

# Monkeypatch __getattribute__ onto base after IC warm-up
def custom_ga(self, name):
    if name == "x":
        return getattr(object, dunder_ga)(self, name) + 500
    return getattr(object, dunder_ga)(self, name)
setattr(DynBase, dunder_ga, custom_ga)
print("dyn6:", get_x(d))
delattr(DynBase, dunder_ga)
print("dyn7:", get_x(d))

# Monkeypatch __getattr__ when property raises AttributeError
class PropFallBase:
    @property
    def p(self):
        raise AttributeError("from_prop")


class PropFallSub(PropFallBase):
    pass


def get_p(o):
    return o.p


pf = PropFallSub()
try:
    get_p(pf)
except AttributeError as e:
    print("pf0:", str(e))
setattr(PropFallBase, dunder_g, lambda self, name: "fallback:" + name)
print("pf1:", get_p(pf))
delattr(PropFallBase, dunder_g)

# 5. Dynamic class creation + GC collection (IC must never keep dead classes or crash)
collected = 0


def make_and_use(i):
    class Temp:
        val = i
        def f(self):
            return self.val + 1
    t = Temp()
    return t.val + t.f()


acc = 0
for i in range(60):
    acc += make_and_use(i)
    if i % 15 == 0:
        gc.collect()
gc.collect()
print("gc_ic_acc:", acc)

# 6. Cached hashes on tuple & str + sbuf mutation + unhashable tuple + dict/set parity
t_ok = ("alpha", 1, (2, "beta"))
h1 = hash(t_ok)
h2 = hash(t_ok)
print("tup_hash_eq:", h1 == h2, t_ok == ("alpha", 1, (2, "beta")), t_ok == ("alpha", 1, (2, "gamma")))

t_bad = (1, [2, 3])
errs = 0
for _ in range(3):
    try:
        hash(t_bad)
    except TypeError:
        errs += 1
print("tup_unhashable_errs:", errs)

# Verify str append (sbuf fast path) does not produce stale hashes
s = "start_" * 20
d_str = {}
for i in range(10):
    d_str[s] = i
    s = s + str(i) + "_chunk_" * 5
print("sbuf_dict_len:", len(d_str), d_str["start_" * 20], s in d_str)

# Set difference against dict and equal-int/float keys
sd = {1, 2, 3, "a", ("x", 1)}
dd = {1.0: "one", "a": "A", ("x", 1): "T"}
print("set_diff:", sorted(str(x) for x in sd.difference(dd)))

# Subclass of str and tuple equality & hashing
class MyStr(str):
    pass


class MyTup(tuple):
    pass


ms = MyStr("alpha")
mt = MyTup(("alpha", 1, (2, "beta")))
dm = {"alpha": 10, t_ok: 20}
print("sub_lookup:", dm[ms], dm[mt], ms == "alpha", mt == t_ok)
