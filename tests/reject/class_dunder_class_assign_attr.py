# expect-error: dunder attributes are not supported: '.__class__'
class A:
    pass

o = A()
o.__class__ = A
