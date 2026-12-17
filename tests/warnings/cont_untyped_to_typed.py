# An untyped function forwards a list[int] to a typed function that appends a str: the typed store warns.
# warning: 4: parameter 'a' of add is declared list[int] at line 3, but str is appended here [-Wannotation]
def add(a: list[int]) -> None:
    a.append("s")

def run(x):
    add(x)

xs: list[int] = [1]
run(xs)
print(xs)
y: int = xs[1]
print(y)
