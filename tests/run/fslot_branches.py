# a float slot assigned an int on one path and a float on another
def branch(n: int) -> float:
    x: float = 0
    if n > 0:
        x = n
    elif n < 0:
        x = n / 2
    return x


def pick(c: bool) -> float:
    r: float
    if c:
        r = 1
    else:
        r = 1.5
    return r


def nested(a: bool, b: bool) -> float:
    y: float = 0
    if a:
        if b:
            y = 1
        else:
            y = 2.0
    else:
        y = 3
    return y


for n in range(-3, 4):
    r = branch(n)
    print(n, r, r + 1, r * 2, r / 2)
print(pick(True), pick(False))
print(pick(True) + 1, pick(False) + 1)
print(nested(True, True), nested(True, False), nested(False, True), nested(False, False))
x: float = 0
for i in range(6):
    if i % 2 == 0:
        x = i
    else:
        x = i + 0.5
    print(i, x, x * 2, x // 1, x % 2)
