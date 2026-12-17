class C:
    def __init__(self, x, *rest, tag="t", **opts):
        self.x = x
        self.rest = rest
        self.tag = tag
        self.opts = opts

    def m(self, a, *more, w=0):
        return (self.x, a, more, w)


c = C(1, 2, 3, tag="u", q=5)
print(c.x, c.rest, c.tag, c.opts)
print(c.m(1, 2, 3, w=4))
args = [10, 20]
print(c.m(*args))
print(c.m(*args, w=1))
d = C(*args, **{"tag": "z"})
print(d.x, d.rest, d.tag, d.opts)
m = c.m
print(m(5, 6, w=7))
K = C
e = K(9, 8, tag="k")
print(e.rest, e.tag)
lam = lambda *a, **k: (a, k)
print(lam(1, 2, x=3))
print(lam(*args, **{"y": 1}))
