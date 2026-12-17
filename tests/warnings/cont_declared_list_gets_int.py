# An annotated list variable later receives an int.
# warning: 4: xs is declared list[int] at line 3, but int is assigned here [-Wannotation]
xs: list[int] = [1]
xs = 5
print(xs)
