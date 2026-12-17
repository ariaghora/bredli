# expect-error: dunder attributes are not supported: '.__name__'
class A:
    pass

A.__name__ = 'Z'
