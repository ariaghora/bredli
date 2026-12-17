x = 1
del x
try:
    del x
except NameError as e:
    print('NameError', e)


def rd() -> int:
    return g


g = 4
print(rd())
n = 0
while n < 3:
    try:
        print(g)
    except NameError as e:
        print('NameError', e)
    n += 1
    if n == 1:
        del g
    if n == 2:
        g = 9


def h(k: int) -> int:
    r = 0
    for i in range(k):
        if i == 1:
            del r
        else:
            try:
                r = r + i
            except UnboundLocalError as e:
                print('ULE', e)
                r = 50
    return r


print(h(4))


def g2() -> None:
    q = 1
    del q
    try:
        print(q)
    except UnboundLocalError as e:
        print('UnboundLocalError', e)
    q = 3
    print(q)


g2()
vals = [1, 2]
try:
    del vals
    print(len(vals))
except NameError as e:
    print('NameError', e)
finally:
    print('fin')
m = 3
try:
    m = 4
    del m
except NameError:
    print('no')
try:
    print(m)
except NameError as e:
    print('NameError', e)
