# A value that contradicts a PEP 604 `int | str` annotation warns.
# warning: 4: x is declared Union[int, str] at line 3, but float is assigned here [-Wannotation]
x: int | str = 1
x = 2.5
print(x)
