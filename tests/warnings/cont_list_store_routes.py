# List element stores: insert, extend, += and subscript store all warn and widen.
# warning: 7: xs is declared list[int] at line 6, but str is inserted here [-Wannotation]
# warning: 9: xs is declared list[int] at line 6, but str is added here [-Wannotation]
# warning: 11: xs is declared list[int] at line 6, but str is added here [-Wannotation]
# warning: 13: xs is declared list[int] at line 6, but str is stored here [-Wannotation]
xs: list[int] = [1]
xs.insert(0, "i")
print(xs)
xs.extend(["e"])
print(xs)
xs += ["p"]
print(xs)
xs[0] = "s"
print(xs)
y: int = xs[0]
print(y)
