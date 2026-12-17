# The person-visible case: a list[int] gets a str appended, then an int variable reads it.
# warning: 4: xs is declared list[int] at line 3, but str is appended here [-Wannotation]
xs: list[int] = [1]
xs.append("a")
print(xs)
y: int = xs[1]
print(y)
