class A:
    pass


class B(A):
    pass


xs = [A(), 5, B()]
print(getattr(xs[0], '__class__'))
print(getattr(xs[1], '__class__'))
print(getattr(xs[2], '__class__'), getattr(xs[2], '__class__') is B)
print(getattr(A, '__class__'))
