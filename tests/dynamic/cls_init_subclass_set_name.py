class Base:
    subs = []
    def __init_subclass__(cls, tag=None, **kw):
        super().__init_subclass__(**kw)
        Base.subs.append((cls.__name__, tag))

class C1(Base, tag="one"):
    pass
class C2(Base):
    pass
print(Base.subs)

class Desc:
    def __set_name__(self, owner, name):
        self.name = name
        print("set_name", owner.__name__, name)

class H:
    a = Desc()
    b = Desc()
print(H.a.name, H.b.name)

K = type("K", (Base,), {"z": 1, "m": lambda self: self.z + 1})
print(K().m(), K.__name__, Base.subs[-1])
try:
    class Bad(Base, nope=1):
        pass
except TypeError as e:
    print("TypeError", e)
