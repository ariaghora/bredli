# expect-error: dunder attributes are not supported: '__pow__'
# python3 prints a complex number here; reading a special method of a builtin value is not supported, so getattr() of one is a compile error
class F(float):
    pass


f = F(-8.0)
print(getattr(f, "__pow__")(0.5))
