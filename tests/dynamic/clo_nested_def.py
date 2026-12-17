def outer(x):
    def inner(y):
        return x + y

    return inner(1)


def make():
    def inner():
        return 1

    return inner


def make_adder(n):
    def add(k, scale=2):
        return (k + n) * scale

    return add


class A:
    def outer(self) -> int:
        def inner() -> int:
            return 1

        return inner()

    def getter(self):
        return lambda: self.v

    def __init__(self, v: int = 5) -> None:
        self.v = v


print(outer(1))
print(make()())
add3 = make_adder(3)
print(add3(1), add3(1, 3))
print(add3.__name__, add3.__qualname__)
print(A().outer())
print(A(9).getter()())
fs = [make_adder(i) for i in range(3)]
print([f(10) for f in fs])


def fact(n):
    def go(k):
        return 1 if k <= 1 else k * go(k - 1)

    return go(n)


print(fact(10))
