# a field created only from outside the class can be deleted too
class A:
    def __init__(self) -> None:
        self.a = 1

def mk(v: int) -> A:
    r = A()
    r.zz = v
    return r

xs = [mk(3)]
delattr(xs[0], 'zz')
print(hasattr(xs[0], 'zz'))
xs[0].zz = 4
print(xs[0].zz)
z = mk(5)
del z.zz
print(hasattr(z, 'zz'), z.a)
