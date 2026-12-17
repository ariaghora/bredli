# Passing a list[int] through an untyped function that appends a str: canopy cannot attribute the store
# to the annotation, so it widens conservatively and emits no warning; the program behaves like python3.
def add(a):
    a.append("s")

xs: list[int] = [1]
add(xs)
print(xs)
y: int = xs[1]
print(y)
