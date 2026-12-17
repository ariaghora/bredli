# expect-error: dunder attributes are not supported: '.__qualname__'
class A:
    pass

A.__qualname__ = 'Z'
