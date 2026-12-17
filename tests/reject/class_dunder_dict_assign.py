# expect-error: dunder attributes are not supported: '.__dict__'
class A:
    pass

o = A()
o.__dict__ = {}
