class A:
    pass


class B(A):
    pass


a = A()
b = B()
print(isinstance(None, int | None))
print(isinstance(3, int | None))
print(isinstance("s", int | None))
print(isinstance(None, None | int))
print(isinstance(None, int | str))
print(isinstance(None, list | dict | None))
print(isinstance([], list | None))
print(isinstance(a, A | None))
print(isinstance(b, A | None))
print(isinstance(None, A | None))
print(isinstance(a, int | None))
print(isinstance(True, int | None))
print(isinstance(2.5, int | None))
print(isinstance(2.5, float | None))
print(isinstance(None, object | None))
items = [None, 1, "x", 2.5, [1], a, True]
for v in items:
    print(isinstance(v, int | None), isinstance(v, str | None), isinstance(v, A | None), isinstance(v, list | float))


def f(x):
    return isinstance(x, int | None)


print(f(None), f(3), f("a"))
