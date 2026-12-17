# The Ellipsis constant: value, repr and type name.
x = ...
print(x)
print(repr(...), type(...).__name__)
print(x is ...)
print(x == ...)
print(Ellipsis is ..., x != ...)


def f(a: int = 0) -> None:
    ...


f()
print(bool(...))
d = {'k': ...}
print(d)
print([..., 1])
