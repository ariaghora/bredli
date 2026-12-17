# a local variable of a function holds different types depending on the argument; one variable, several types
def kinds(n: int) -> str:
    v = n
    out = type(v).__name__
    if n % 2 == 0:
        v = str(n) + "!"
    out += " " + type(v).__name__
    if n % 3 == 0:
        v = [n, n]
    out += " " + type(v).__name__
    if n % 5 == 0:
        v = None
    out += " " + type(v).__name__
    return out


for i in range(1, 11):
    print(i, kinds(i))


def describe(n: int) -> str:
    r = 0
    for i in range(n):
        if i == 2:
            r = "two"
        elif i == 4:
            r = [i]
        elif i == 6:
            r = 0.5
        print(i, r, type(r).__name__)
    return repr(r)


print(describe(8))
print(describe(1))
print(describe(0))
