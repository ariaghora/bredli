# The same function called with a matching int and a mismatching str: both copies work.
# warning: 6: parameter 'a' of f is int (line 3), but str is passed here [-Wannotation]
def f(a: int) -> int:
    return a

print(f(3), f("x"), f(True))
