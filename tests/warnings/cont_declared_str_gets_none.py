# An annotated str variable later receives None.
# warning: 4: x is declared str at line 3, but None is assigned here [-Wannotation]
x: str = "a"
x = None
print(x)
