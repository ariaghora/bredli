class A:
    pass


xs = [A(), 5]
print(hasattr(xs[0], '__class__'), hasattr(xs[1], '__class__'))
print(hasattr(A, '__name__'), hasattr(xs[0], '__name__'), hasattr(A, '__dict__'))
