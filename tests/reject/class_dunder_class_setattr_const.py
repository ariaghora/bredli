# expect-error: dunder attributes are not supported: '__class__'
class A:
    pass

xs = [A(), 5]
setattr(xs[0], '__class__', 3)
