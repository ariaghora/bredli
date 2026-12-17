# type(f).__name__ and isinstance of function values and other values
def f(x):
    return x


g = lambda x: x
vals = [f, g, 1, "s", None]
for v in vals:
    print(type(v).__name__, isinstance(v, int), isinstance(v, str))
print(type(f).__name__ == type(g).__name__)
