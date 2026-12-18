# Wave 3a parser gaps: genexpr-in-lambda, annotated attr/subscript assignment, zero-arg super() in closures.

# 1. Generator expression as a value inside a lambda
def consume(it):
    out = []
    for v in it:
        out.append(v)
    return out

f1 = lambda xs: consume(x * 2 for x in xs)
print("genlam1:", f1([1, 2, 3]))

def outer(k):
    return lambda xs: consume(x + k for x in xs if x > 1)
print("genlam2:", outer(10)([1, 2, 3]))

class Base:
    def __init__(self, args):
        self.args = args

class Sub(Base):
    doubled = lambda self: consume(a * 2 for a in self.args)

print("genlam3:", Sub([3, 4, 5]).doubled())

f4 = lambda k: lambda xs: consume(x + k for x in xs)
print("genlam4:", f4(100)([1, 2]))

fs = [lambda xs: consume(x + k for x in xs) for k in range(3)]
print("genlam5:", [fn([10]) for fn in fs])

# 2. Annotated assignment to an attribute or subscript
class Box:
    def __init__(self):
        self.val: int = 42
        self.d: dict[str, int] = {}
        self.d["k"]: int = 99

b = Box()
print("ann1:", b.val, b.d["k"])

called = []
def get_obj():
    called.append("obj")
    return b

def get_key():
    called.append("key")
    return "missing"

get_obj().y: int
b.d[get_key()]: int
xs = [1, 2, 3]
xs[0:2]: list[int]
print("ann2:", called, hasattr(b, "y"), "missing" in b.d)

# 3. Zero-arg super() in nested closures and conditional methods of local classes
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return f"animal:{self.name}"

class Dog(Animal):
    def run_def(self):
        def helper(obj):
            return "helper:" + super().speak()
        return helper(self)

    def run_lam(self):
        fn = lambda obj: "lam:" + super().speak()
        return fn(self)

    def run_comp(self):
        return [super().speak() for _ in range(2)]

d = Dog("rex")
print("sup1:", d.run_def())
print("sup2:", d.run_lam())
print("sup3:", d.run_comp())

def make_wrapper(wrapped, use_new):
    class wrapper(wrapped):
        if use_new:
            def __new__(cls, *args, **kwargs):
                obj = super().__new__(cls)
                obj.tag = "via_new"
                return obj
        else:
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.tag = "via_init"
    return wrapper

W1 = make_wrapper(Animal, True)
W2 = make_wrapper(Animal, False)
w1 = W1("cat")
w2 = W2("bird")
print("sup4a:", w1.name, w1.tag, w1.speak())
print("sup4b:", w2.name, w2.tag, w2.speak())
