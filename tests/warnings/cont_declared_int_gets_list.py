# An annotated int variable later receives a list.
# warning: 4: x is declared int at line 3, but list[int] is assigned here [-Wannotation]
x: int = 1
x = [1]
print(x)
