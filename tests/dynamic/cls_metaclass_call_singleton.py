class Sing(type):
    _inst = {}
    def __call__(cls, *a, **k):
        if cls not in Sing._inst:
            Sing._inst[cls] = super().__call__(*a, **k)
        return Sing._inst[cls]

class One(metaclass=Sing):
    def __init__(self):
        print("init")
print(One() is One())

class Upper(type):
    def __new__(m, name, bases, ns):
        ns = {k.upper() if not k.startswith("__") else k: v for k, v in ns.items()}
        return super().__new__(m, name, bases, ns)
class U(metaclass=Upper):
    foo = 1
print(U.FOO, hasattr(U, "foo"))
class Meta2(type):
    pass
class Meta3(type):
    pass
try:
    class X(metaclass=Meta2): pass
    class Y(metaclass=Meta3): pass
    class Z(X, Y): pass
except TypeError as e:
    print("TypeError", str(e)[:40])
