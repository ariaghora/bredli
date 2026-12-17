# conditional expressions with a bool branch and an int branch, stored in int slots
def pick(c: bool) -> int:
    return True if c else 2


def pick_rev(c: bool) -> int:
    return 2 if c else False


def pick_bools(c: bool) -> int:
    return True if c else False


t: bool = True
n: bool = False
x: int = True if t else 2
y: int = True if n else 2
print(x, y)
u: int = 5 if t else False
v: int = 5 if n else False
print(u, v)
print(pick(True), pick(False), pick_rev(True), pick_rev(False))
print(pick_bools(True), pick_bools(False))
w: int = True if t else (False if n else 2)
z: int = True if n else (False if n else 2)
print(w, z)
print((True if t else 2) + 1, (True if n else 2) + 1)
print(str(True if t else 2), str(True if n else 2))
for k in range(4):
    r: int = True if k % 2 == 0 else k
    print(k, r)
