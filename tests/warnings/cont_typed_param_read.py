# A typed function reading a contradicted element returns a widened value; the caller widens its int slot.
# warning: 7: xs is declared list[int] at line 6, but str is appended here [-Wannotation]
def first(xs: list[int]) -> int:
    return xs[0]

xs: list[int] = [1]
xs.append("a")
print(xs)
y: int = first(xs)
print(y)
