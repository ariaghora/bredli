# The same function is called with a matching argument (typed copy) and mismatching arguments (Value copy).
# warning: 5: xs is declared list[int] at line 4, but str is appended here [-Wannotation]
# warning: 13: parameter 'n' of take is int (line 8), but str is passed here [-Wannotation]
xs: list[int] = [1]
xs.append("a")
print(xs)

def take(n: int) -> int:
    return n

print(take(5))
print(take(xs[1]))
print(take("z"))
