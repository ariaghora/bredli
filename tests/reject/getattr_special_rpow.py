# expect-error: dunder attributes are not supported: '__rpow__'
# python3 prints a complex number here
class F(float):
    pass


g = F(0.5)
print(getattr(g, "__rpow__")(-8.0))
