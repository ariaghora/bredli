# the return type depends on the branch: str, int or float
def pick(n):
    if n < 0:
        return "negative"
    if n == 0:
        return 0
    if n > 100:
        return None
    return n * 1.5


for n in [-5, 0, 4, 200, 7]:
    r = pick(n)
    print(n, repr(r), type(r).__name__)
print(pick(-1) + "!")
print(pick(10) + 1)
print(pick(2.5), pick(-2.5))
