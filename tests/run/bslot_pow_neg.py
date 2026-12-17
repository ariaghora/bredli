# float slot holding a bool or int: ** with a literal negative exponent gives a float
f: float = True
r: float = f ** -1
print(r)
r2: float = f ** -1.0
print(r2)
r3: float = f ** 2.0
print(r3)
f = 4
r4: float = f ** -1
print(r4)
r5: float = f ** -1.0
print(r5)
f = 2.0
r6: float = f ** -1
print(r6)
f = -2
r7: float = f ** -1
print(r7)


def inv(x: float) -> float:
    r: float = x ** -1
    return r


print(inv(True), inv(1), inv(2), inv(0.5), inv(-4))
print(inv(False + 1), inv(True + True))
