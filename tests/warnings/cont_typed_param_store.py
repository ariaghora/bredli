# A container passed to a typed function that appends a wrong element warns inside the function and widens the caller's list.
# warning: 4: parameter 'a' of add is declared list[int] at line 3, but str is appended here [-Wannotation]
def add(a: list[int]) -> None:
    a.append("s")

xs: list[int] = [1]
add(xs)
print(xs)
y: int = xs[1]
print(y)
