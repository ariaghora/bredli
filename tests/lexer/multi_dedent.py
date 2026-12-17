# several dedents at once, at different depths
if 1:
    if 2:
        if 3:
            if 4:
                x = 1
y = 2
while 1:
    if 1:
        if 1:
            pass
        z = 1
    w = 1
v = 1


def f() -> None:
    for i in range(3):
        if i:
            while i:
                break
        else:
            pass
    return None


if 1:
    a = 1
elif 2:
    b = 1
else:
    c = 1
