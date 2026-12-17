# expect-error: dunder attributes are not supported: '.__name__'
class A:
    pass

type(A()).__name__ = 'Z'
