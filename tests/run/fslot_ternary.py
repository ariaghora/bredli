# a conditional expression with an int branch and a float branch assigned to a float
def sel(c: bool) -> float:
    return 1 if c else 2.5


for i in range(4):
    v: float = i if i % 2 == 0 else i + 0.5
    print(i, v, sel(i % 2 == 0))
w: float = 4 if True else 1.5
print(w, w + 1)
