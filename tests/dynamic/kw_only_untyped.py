def u(a, *, b, c=3):
    return (a, b, c)


print(u(1, b=2))
print(u(1.5, c="z", b=[1]))
h2 = lambda a, *, b=5: a + b
print(h2(1))
h3 = lambda *, k=4: k * 2
print(h3())


def w(x, *, y=7):
    return x + y


fn = w
print(fn(1))


class Q:
    def m(self, a, *, z=1, y=2):
        return a + z * 10 + y * 100


q = Q()
print(q.m(1), q.m(1, y=3), q.m(1, z=0, y=0))
