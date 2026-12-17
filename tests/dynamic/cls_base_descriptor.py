NAME = ''.join(['__isabstract', 'method__'])


def flag(o):
    return getattr(o, NAME)


class AbstractCM(classmethod):
    def __init__(self, fn_):
        setattr(fn_, NAME, True)
        super().__init__(fn_)


class AbstractSM(staticmethod):
    def __init__(self, fn_):
        setattr(fn_, NAME, True)
        super().__init__(fn_)


class AbstractProp(property):
    pass


class K:
    @AbstractCM
    def make(cls, x):
        return (cls.__name__, x)

    @AbstractSM
    def util(x):
        return x * 2

    @AbstractProp
    def p(self):
        return 5


print(K.make(3), K().make(4), K.util(3), K().util(5), K().p)
print(flag(K.make), flag(K.util), type(K.__dict__['make']).__name__)
print(isinstance(K.__dict__['make'], classmethod), isinstance(K.__dict__['util'], staticmethod), isinstance(K.__dict__['p'], property))
print(isinstance(K.__dict__['make'], AbstractCM), isinstance(K.__dict__['util'], classmethod))
print(issubclass(AbstractCM, classmethod), AbstractCM.__mro__[1].__name__, AbstractProp.__bases__[0].__name__)


class Plain(classmethod):
    pass


class Q:
    @Plain
    def m(cls):
        return cls


print(Q.m() is Q, Q().m() is Q)
for args in [(1, 2), ()]:
    try:
        Plain(*args)
    except TypeError as e:
        print(e)
