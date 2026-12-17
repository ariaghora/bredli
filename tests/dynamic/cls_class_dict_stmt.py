class A:
    """doc"""
    x = 1

    def __init__(self):
        self.b = 1
        self.a, self.c = 1, 2
        self.b += 1

    def m(self):
        self.z = 3

        def inner():
            pass


class B(A):
    y = 2


def deco(c):
    return c


@deco
class D:
    pass


print(list(A.__dict__))
print(A.__dict__['__static_attributes__'], A.__dict__['__firstlineno__'], A.__dict__['__module__'])
print(list(B.__dict__))
print(B.__dict__['__static_attributes__'], B.__dict__['__firstlineno__'])
print(A.__dict__['__doc__'], B.__dict__['__doc__'])
print(D.__dict__['__firstlineno__'], list(D.__dict__))
