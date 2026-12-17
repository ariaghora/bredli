# function definitions with int, float, str, bool params and returns
def add(a: int, b: int) -> int:
    return a + b


def half(x: float) -> float:
    return x / 2


def greet(name: str, excited: bool) -> str:
    if excited:
        return 'Hello, ' + name + '!'
    return 'Hello, ' + name


def is_positive(n: int) -> bool:
    return n > 0


def mixed(a: int, b: float, c: str, d: bool) -> str:
    return str(a) + '|' + str(b) + '|' + c + '|' + str(d)


def const() -> int:
    return 42


print(add(2, 3), add(-5, 5), add(const(), const()))
print(half(5.0), half(-3.0), half(0.0))
print(greet('World', True), greet('there', False))
print(is_positive(5), is_positive(0), is_positive(-5))
print(mixed(1, 2.5, 'x', True))
r: int = add(add(1, 2), add(3, 4))
print(r)
print(add(True, True), half(3))
