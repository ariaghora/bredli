# PEP 604 `X | Y` annotations in variables, parameters, returns and class-level fields
label: int | str = 1
print(label)
label = "one"
print(label)


def describe(x: int | str) -> str:
    if isinstance(x, int):
        return "int " + str(x + 1)
    return "str " + x.upper()


def twice(x: int | str | float) -> int | str | float:
    return x * 2


class Box:
    value: int | str

    def __init__(self, v: int | str) -> None:
        self.value = v

    def show(self) -> str:
        return str(self.value)

    def duplicated(self, x: int | int | str) -> str:
        return str(x)


b = Box("a")
print(b.show(), type(b.value).__name__)
b.value = 3
print(b.show(), b.value)
print(describe(1), describe("ab"), twice(3), twice("x"), twice(1.5))
print(b.duplicated(7), b.duplicated("q"))
