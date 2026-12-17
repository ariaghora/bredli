# truthiness of containers and strings; and/or/not with containers; bool() of containers
e1: list[int] = []
e2: dict[str, int] = {}
e3 = ()
print(bool(e1), bool(e2), bool(e3), bool([0]), bool({"a": 0}), bool((0,)), bool(""), bool("0"))
vals = [[], [0], [[]]]
for v in vals:
    if v:
        print("truthy", v)
    else:
        print("falsy", v)
x = e1 or [1, 2]
y = [3] or [4]
z = e1 and [5]
print(x, y, z, not e1, not [0], not e2, not e3)
if e1 or e2 or e3:
    print("never")
n = 0
while [1, 2][n:]:
    n += 1
print(n)
print("yes" if e2 else "no", "yes" if {"k": 1} else "no", [1] and "last", "" or [])
