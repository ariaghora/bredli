log = []


class LogDict(dict):
    def __setitem__(self, k, v):
        if not k.startswith("__"):
            log.append(("set", k))
        super().__setitem__(k, v)

    def __getitem__(self, k):
        if not k.startswith("__"):
            log.append(("get", k))
        return super().__getitem__(k)

    def __delitem__(self, k):
        if not k.startswith("__"):
            log.append(("del", k))
        super().__delitem__(k)


class Meta(type):
    @classmethod
    def __prepare__(mcls, name, bases, **kwds):
        log.append(("prepare", name, len(bases), sorted(kwds.items())))
        base_ns = super().__prepare__(name, bases, **kwds)
        d = LogDict(base_ns)
        d["injected"] = kwds.get("seed", 0)
        return d

    def __new__(mcls, name, bases, ns, **kwds):
        log.append(("new", name, type(ns).__name__, sorted(kwds.items())))
        return super().__new__(mcls, name, bases, ns)


class Base(metaclass=Meta, seed=10):
    a = injected + 1
    b = a + 2

    def get_b(self):
        return self.b

    class Inner:
        val = 99

    c = (d := 5) + 1
    del a


class Sub(Base, seed=20):
    x = injected + 5


print("Base.b:", Base.b, "Base.c:", Base.c, "Base.d:", Base.d, "has a:", hasattr(Base, "a"))
print("Base.Inner.val:", Base.Inner.val)
print("Base().get_b():", Base().get_b())
print("Sub.x:", Sub.x, "Sub.b:", Sub.b)
print("type.__prepare__:", type.__prepare__("X", ()))
print("log:", log)
