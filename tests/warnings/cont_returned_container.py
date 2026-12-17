# Returning a container: aliases widen when a caller appends a contradictory element.
# warning: 10: xs is declared list[int] at line 9, but str is appended here [-Wannotation]
# warning: 17: first is declared list[int] at line 14, but str is appended here [-Wannotation]
def make() -> list[int]:
    out: list[int] = []
    out.append(1)
    return out

xs: list[int] = make()
xs.append("a")
print(xs)
y: int = xs[1]
print(y)
def first() -> list[int]:
    return [1]

first().append("z")
print(first())
