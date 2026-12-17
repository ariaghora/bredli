flag = False
if flag and (w := 1):
    pass
try:
    print(w)
except NameError as e:
    print('NameError', e)


def f(c: bool) -> int:
    if c or (v := 3) > 1:
        pass
    try:
        return v
    except UnboundLocalError as e:
        print('ULE', e)
    return -1


print(f(True), f(False))
n = 3 if (p := 1) else 4
print(n, p)
m = 0 if flag else (p2 := 8)
print(m, p2)
print(7 if flag else (p3 := 8), p3)
