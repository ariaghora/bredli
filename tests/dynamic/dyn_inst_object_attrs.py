# the attributes every instance has through object: hasattr is True for them, also with names built at run time
class A:
    def __init__(self) -> None:
        self.x = 1

class B:
    pass

objs = [A(), B()]
names = ['x', '__doc__', '__module__', '__init__', '__eq__', '__dict__', '__class__', '__weak' + 'ref__', '__hash__', '__str__', '__repr__', '__lt__', '__nope__', 'y', '__static_attributes__', '__firstlineno__']
for o in objs:
    for n in names:
        print(n, hasattr(o, n))
print(getattr(objs[0], '__mod' + 'ule__'))
print(getattr(objs[1], '__weak' + 'ref__', 5))
print(getattr(objs[1], '__no' + 'pe__', 6))
