class A:
    pass


xs = [A, 1]
T = xs[0].__class__
N = T("N", (), {})
print(T is type, N.__name__)
