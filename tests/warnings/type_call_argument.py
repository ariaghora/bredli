# A direct call passing str to an int parameter.
# warning: 7: parameter 'a' of f is int (line 3), but str is passed here [-Wannotation]
def f(a: int) -> int:
    return a


print(f("x"))
