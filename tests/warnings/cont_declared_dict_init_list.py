# A dict annotation initialized with a list.
# warning: 3: d is declared dict[str, int] at line 3, but list[int] is assigned here [-Wannotation]
d: dict[str, int] = [1]
print(d)
