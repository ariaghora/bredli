# A function declared -> int returns a list.
# warning: 4: f is declared to return int (line 3), but list[int] is returned here [-Wannotation]
def f() -> int:
    return [1]


print(f())
