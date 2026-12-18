# Step 2a differential test: closures, def signatures, decorators, classes, metaclasses, super()
ns = {}
exec("""
def make_counter(start=0):
    count = start
    def inc(step=1, *, mul=1):
        nonlocal count
        count += step * mul
        return count
    def get():
        return count
    return inc, get

def tag(prefix):
    def deco(fn):
        def wrapped(*args, **kwargs):
            return prefix + ':' + str(fn(*args, **kwargs))
        return wrapped
    return deco

@tag('RES')
def compute(a, /, b=2, *rest, scale=1, **kw):
    return (a + b + sum(rest) + kw.get('extra', 0)) * scale

def fact(n):
    if n <= 1:
        return 1
    return n * fact(n - 1)

class TrackingMeta(type):
    @classmethod
    def __prepare__(mcls, name, bases):
        return {'prepared': True}
    def __new__(mcls, name, bases, namespace):
        namespace['meta_tag'] = 'M_' + name
        return super().__new__(mcls, name, bases, namespace)

class Base(metaclass=TrackingMeta):
    def __init__(self, v):
        self._v = v
    def describe(self):
        return 'Base(' + str(self._v) + ')'
    @property
    def val(self):
        return self._v
    @val.setter
    def val(self, nv):
        self._v = nv
    @classmethod
    def kind(cls):
        return cls.__name__
    @staticmethod
    def helper(x):
        return x + 1

def add_mark(cls):
    cls.marked = 'yes'
    return cls

@add_mark
class Child(Base):
    def describe(self):
        return 'Child->' + super().describe()
""", ns)

inc1, get1 = ns["make_counter"](10)
inc2, get2 = ns["make_counter"](100)
print("closures:", inc1(), inc1(5), inc1(2, mul=3), get1(), inc2(), get2())
print("deco:", ns["compute"](1, 2, 3, 4, scale=2, extra=5))
print("fact:", ns["fact"](6))

Child = ns["Child"]
ch = Child(42)
ch.val = 50
print("class:", ch.describe(), ch.val, Child.kind(), Child.helper(9), Child.prepared, Child.meta_tag, Child.marked, isinstance(ch, ns["Base"]))
