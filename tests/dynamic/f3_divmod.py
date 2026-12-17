class D:
    def __divmod__(self, o):
        return ("dm", o)

    def __rdivmod__(self, o):
        return ("rdm", o)


def show(g):
    try:
        print(repr(g()))
    except Exception as e:
        print("EXC", type(e).__name__, e)


show(lambda: divmod(7, 2))
show(lambda: divmod(-7, 2))
show(lambda: divmod(7, -2))
show(lambda: divmod(-7, -2))
show(lambda: divmod(0, 5))
show(lambda: divmod(7.5, 2))
show(lambda: divmod(-7.5, 2))
show(lambda: divmod(7, 2.5))
show(lambda: divmod(7.5, -2))
show(lambda: divmod(-0.0, 3))
show(lambda: divmod(0.0, -3))
show(lambda: divmod(5.0, 0.3))
show(lambda: divmod(1e300, 7))
show(lambda: divmod(2**70, 7))
show(lambda: divmod(-(2**70), 7))
show(lambda: divmod(7, 2**70))
show(lambda: divmod(2**70, 2**65))
show(lambda: divmod(True, 2))
show(lambda: divmod(-(2**63), -1))
show(lambda: divmod(float("inf"), 2))
show(lambda: divmod(1, 0))
show(lambda: divmod(1.0, 0.0))
show(lambda: divmod(1, 0.0))
show(lambda: divmod(1.5, 0))
show(lambda: divmod("a", 1))
show(lambda: divmod(1, "a"))
show(lambda: divmod(D(), 3))
show(lambda: divmod(3, D()))
show(lambda: divmod([1], 2))
q, r = divmod(17, 5)
print(q, r)
for x, y in [(9, 4), (-9, 4), (9.5, 2)]:
    q, r = divmod(x, y)
    print(x, y, q, r, q * y + r == x)
