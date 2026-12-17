# type(name, bases, namespace) creates a class at run time (was tests/reject/mut_type_three_args.py)
def hello(self):
    return "hello from " + self.name


class Base:
    def __init__(self, name):
        self.name = name

    def who(self):
        return "Base " + self.name


Made = type('Made', (), {})
print(Made().__class__.__name__)
K = type("K", (Base,), {"hello": hello, "tag": 7})
k = K("kay")
print(k.hello())
print(k.who())
print(K.tag, k.tag)
print(K.__name__, type(k) is K, isinstance(k, Base), issubclass(K, Base))
J = type("J", (), {})
print(J.__name__, type(J).__name__)
print(type(k).__name__, k.__class__.__name__)
