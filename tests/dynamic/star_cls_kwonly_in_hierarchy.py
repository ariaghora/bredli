class Base:
    def f(self, a, *, scale=1):
        return a * scale


class Child(Base):
    pass


class Other(Base):
    def f(self, a, *, scale=2, extra=0):
        return a * scale + extra


print(Child().f(2))
print(Child().f(2, scale=5))
print(Other().f(2), Other().f(2, extra=1), Other().f(3, scale=3, extra=1))
for o in [Base(), Child(), Other()]:
    print(o.f(4, scale=3))
try:
    Child().f(2, 3)
except TypeError as e:
    print(e)
try:
    Child().f(2, sacle=3)
except TypeError as e:
    print(e)
