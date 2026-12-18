# Test descriptor protocol on special methods (@staticmethod/@classmethod/custom __get__) and keyword calls on callable instances.


class NegOne:
    pass


NEG_ONE = NegOne()


class StaticDunder:
    @staticmethod
    def __neg__():
        return "neg-static"

    @classmethod
    def __pos__(cls):
        return f"pos-{cls.__name__}"


class Desc:
    __slots__ = ("tag",)

    def __init__(self, tag):
        self.tag = tag

    def __get__(self, inst, owner=None):
        def fn():
            return f"{self.tag}:{owner.__name__}:{inst is not None}"
        return fn


class Meta(type):
    pass


class CustomDescDunder(metaclass=Meta):
    __neg__ = Desc("neg")


class CallableObj:
    def __init__(self, base):
        self.base = base

    def __call__(self, x, y=10, *, scale=1):
        return (self.base + x + y) * scale


def default_fn(v):
    return v * 3


class WithDefault:
    def run(self, x, fn=default_fn):
        return fn(x)


s = StaticDunder()
print("neg:", -s)
print("pos:", +s)
print("desc_neg:", -CustomDescDunder())

co = CallableObj(5)
print("call_pos:", co(2))
print("call_kw:", co(2, y=20, scale=2))
print("call_all_kw:", co(x=1, scale=4))
print("default:", WithDefault().run(7))
