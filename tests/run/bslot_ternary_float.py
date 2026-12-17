# conditional expressions mixing a bool with a float or int branch, stored in float slots
def pick(c: bool) -> float:
    return False if c else 2.5


def pick_int(c: bool) -> float:
    return True if c else 3


t: bool = True
n: bool = False
x: float = True if t else 2.5
y: float = True if n else 2.5
print(x, y)
u: float = False if t else 3
v: float = False if n else 3
print(u, v)
print(pick(True), pick(False), pick_int(True), pick_int(False))
print((True if t else 2.5) + 1, (True if n else 2.5) + 1)
