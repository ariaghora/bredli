# nesting far beyond CPython's own C recursion limit (~65000): RecursionError in CPython and in canopy
def build(n):
    a = []
    for _ in range(n):
        a = [a]
    return a


x = build(300000)
print(len(x))
print(len(repr(x)))
