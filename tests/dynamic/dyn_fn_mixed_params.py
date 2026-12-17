# some parameters annotated, some not
def label(prefix: str, value) -> str:
    return prefix + "=" + str(value)


def repeat(x, times: int):
    return x * times


def scaled(n: int, k, offset: float = 0.5):
    return n * k + offset


print(label("a", 1), label("b", 2.5), label("c", [1, 2]), label("d", None))
print(repeat("ab", 3), repeat([1], 2), repeat(4, 5), repeat(1.5, 2))
print(scaled(2, 3), scaled(2, 1.5), scaled(2, 3, 1.0))
