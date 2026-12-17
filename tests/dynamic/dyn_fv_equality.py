# function values compare by identity
def f(x):
    return x


def g(x):
    return x


h = f
print(f == f, f == g, f == h, f != g, h != f)
fs = [f, g]
print(f in fs, h in fs, len(fs))
print(f is None, f is not None, bool(f), not f)
