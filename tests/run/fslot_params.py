# an int passed to a float parameter or returned from a -> float function stays an int
def ident(x: float) -> float:
    return x


def twice(x: float) -> float:
    return x * 2


def describe(x: float) -> None:
    print('got', x, str(x))


def make_int() -> float:
    return 5


def make_float() -> float:
    return 5.0


def by_parity(n: int) -> float:
    if n % 2 == 0:
        return n
    return n / 2


print(ident(2))
print(ident(2.0))
print(twice(3))
print(twice(3.5))
describe(7)
describe(7.25)
print(make_int(), make_float())
x = ident(4)
print(x, x + 1, x / 2)
for i in range(5):
    print(i, by_parity(i))
print(ident(-0.0), ident(0), twice(-0.0), twice(0))
