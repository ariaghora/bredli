class A:
    pass


class B:
    def __repr__(self):
        return 'B!'


def g(o, name):
    return getattr(o, name)


a = A()
b = B()
for n in ['__eq__', '__ne__', '__lt__', '__le__', '__gt__', '__ge__']:
    print(n, g(a, n)(a), g(a, n)(b), g(a, n)(1))
print(g(b, '__repr__')(), g(b, '__str__')(), g(b, '__format__')(''))
print(g(a, '__str__')() == repr(a), g(a, '__repr__')() == repr(a), g(a, '__hash__')() == hash(a))
print(g(a, '__format__')('') == str(a), g(a, '__init__')(), g(a, '__init_subclass__')(), g(a, '__subclasshook__')(int))
for call in [lambda: g(a, '__format__')('s'), lambda: g(a, '__init__')(1), lambda: g(a, '__eq__')(), lambda: g(a, '__hash__')(1),
             lambda: g(a, '__setattr__')(1, 2), lambda: g(a, '__format__')(3)]:
    try:
        call()
    except TypeError as e:
        print(e)
g(a, '__setattr__')('q', 5)
print(a.q, g(a, '__getattribute__')('q'))
g(a, '__delattr__')('q')
print(hasattr(a, 'q'))
print([hasattr(a, n) for n in ['__eq__', '__reduce__']])
