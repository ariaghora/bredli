# expect-error: ** with a float operand needs
def root(a: float, b: float) -> float:
    return pow(a, b)


print(root(-8.0, 1 / 3))
