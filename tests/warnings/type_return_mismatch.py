# A function declared -> int returns a string.
# warning: 4: f is declared to return int (line 3), but str is returned here [-Wannotation]
def f() -> int:
    return "a"


print(f())
