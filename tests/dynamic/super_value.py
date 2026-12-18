class A:
    def __init__(self, x):
        self.x = x

    def greet(self, who):
        return f"A:{self.x}:{who}"


class B(A):
    def __init__(self, x, y):
        sup = super()
        sup.__init__(x)
        self.y = y

    def greet(self, who):
        sup = super(B, self)
        return sup.greet(who) + f"/B:{self.y}"

    def meta(self):
        sup = super()
        dunder = "__"
        return (
            getattr(sup, dunder + "thisclass__") == B,
            getattr(sup, dunder + "self__") == self,
            getattr(sup, dunder + "self_class__") == B,
            repr(sup),
            hasattr(sup, "greet"),
            hasattr(sup, "missing_attr"),
            getattr(sup, "missing_attr", "fallback"),
        )


def call_through(sup, who):
    return sup.greet(who)


class C(B):
    def via_helper(self, who):
        return call_through(super(), who)


class RTBase:
    __slots__ = ("val",)

    def __init__(self, v):
        self.val = v

    def label(self):
        return f"RT:{self.val}"


class RTSub(RTBase):
    __slots__ = ("extra",)

    def __init__(self, v, e):
        s = super(RTSub, self)
        s.__init__(v)
        self.extra = e

    def label(self):
        s = super()
        return s.label() + f"+{self.extra}"


b = B(1, 2)
print("b:", b.greet("world"))
print("meta:", b.meta())

c = C(3, 4)
print("c:", c.via_helper("canopy"))

r = RTSub(10, 20)
print("rt:", r.label())
