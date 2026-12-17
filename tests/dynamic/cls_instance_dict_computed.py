def make():
    class A:
        pass

    class B:
        pass

    return A, B


A, B = make()
o = A()
o.q = 1
name = "__dict__"
print(getattr(o, name), hasattr(o, name))
name2 = "__class__"
setattr(o, name2, B)
print(type(o).__name__, o.q)
setattr(o, name, {'k': 1})
print(o.k, o.__dict__)
o.__dict__['m'] = 2
print(o.m)
