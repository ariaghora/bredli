class Meta(type):
    registry = []
    def __new__(mcls, name, bases, ns, **kw):
        cls = super().__new__(mcls, name, bases, ns)
        Meta.registry.append(name)
        cls.kw = kw
        return cls
    def __init__(cls, name, bases, ns, **kw):
        super().__init__(name, bases, ns)
        cls.inited = name
    def __call__(cls, *a, **k):
        o = super().__call__(*a, **k)
        o.made = True
        return o
    def __instancecheck__(cls, inst):
        return inst == 5 or super().__instancecheck__(inst)
    def __subclasscheck__(cls, sub):
        return sub is int or super().__subclasscheck__(sub)
    @property
    def prop(cls):
        return cls.__name__ + "!"
    def meth(cls):
        return "meth" + cls.__name__

class A(metaclass=Meta, flag=1):
    def __init__(self, v=0):
        self.v = v
class B(A):
    pass

print(Meta.registry, A.kw, B.kw, A.inited, B.inited)
print(A(3).made, B().made, A(3).v)
print(isinstance(5, A), isinstance(6, A), issubclass(int, A), issubclass(str, A))
print(A.prop, B.meth(), type(B) is Meta)
