# expect-error: dunder attributes are not supported: '__pow__'
# python3 prints 8.0; the method of a float is not supported
x = 2.0
print(getattr(x, "__pow__")(3.0))
