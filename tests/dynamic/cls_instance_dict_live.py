def make():
    class C:
        def __init__(self, a, b):
            self.b = b
            self.a = a

    return C


C = make()
o = C(1, 2)
d = o.__dict__
print(d, list(d), len(d))
o.z = 3
print(d, 'z' in d)
d['w'] = 4
print(o.w, list(o.__dict__.items()))
del d['a']
print(hasattr(o, 'a'), d)
del o.b
print(d)
d.update({"p": 1, "q": 2})
print(o.p, o.q, d)
for k in o.__dict__:
    print(k, getattr(o, k))
d.clear()
print(d, hasattr(o, 'z'))
o.b = 9
o.a = 8
print(d)
d.pop('b')
print(d, o.__dict__ == d)
e = C(5, 6)
print(e.__dict__ == d, e.__dict__)
print(type(o.__dict__).__name__, o.__dict__ == {'a': 8})
