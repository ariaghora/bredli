# expect-error: dunder attributes are not supported: '__class__'
class A:
    pass

delattr(A(), '__class__')
