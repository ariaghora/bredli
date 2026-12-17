# Wrong-annotation stores into list[int]: -Wannotation warns and runtime promotes in place to match python3.
# warning: 6: parameter 'a' of add_none is declared list[int] at line 5, but None is appended here [-Wannotation]
# warning: 11: xs is declared list[int] at line 9, but str is appended here [-Wannotation]
# warning: 13: xs is declared list[int] at line 9, but float is stored here [-Wannotation]
def add_none(a: list[int]) -> None:
    a.append(None)


xs: list[int] = [1, 2, 3]
alias: list[int] = xs
xs.append("bad")
print(repr(xs), repr(alias))
xs[1] = 2.5
add_none(xs)
print(repr(xs), repr(alias), [type(v).__name__ for v in xs])
