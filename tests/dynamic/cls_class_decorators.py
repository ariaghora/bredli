def deco(c):
    c.tag = c.__name__.lower()
    return c

@deco
class Foo:
    pass

def wrap(c):
    class W(c):
        wrapped = True
    return W

@wrap
class Bar:
    v = 3

print(Foo.tag, Bar.v, Bar.wrapped, Bar.__name__, Bar.__mro__[1].__name__)
def replace(c):
    return 42
@replace
class Gone:
    pass
print(Gone)
