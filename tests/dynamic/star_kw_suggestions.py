def f(alpha, beta=1, *, gamma=2, delta_x=3):
    return (alpha, beta, gamma, delta_x)


def g(a, /, b, *, c):
    return (a, b, c)


class A:
    def __init__(self, width, height=1):
        self.w = width

    def m(self, value, *, flag=0):
        return value


def t(fn, *a, **k):
    try:
        print(fn(*a, **k))
    except TypeError as e:
        print("TypeError", e)


for kw in ["alpa", "Alpha", "ALPHA", "bta", "gama", "delta", "delta_y", "delta_xx", "zzzz", "a", "b", "al", "gamm", "gam", "deltax", "x"]:
    t(f, 1, **{kw: 1})
for kw in ["a", "b", "cc", "d", "bb", "C"]:
    t(g, 1, 2, **{kw: 3})
for kw in ["widht", "hieght", "w", "height2", "self"]:
    t(A, 1, **{kw: 2})
obj = A(1)
for kw in ["valu", "flg", "self", "vlaue"]:
    t(obj.m, 1, **{kw: 2})
h = f
t(h, 1, alph=2)
l = lambda first, second=2: first
t(l, 1, frist=2)
t(l, 1, secnd=3)
t(l, 1, third=3)

