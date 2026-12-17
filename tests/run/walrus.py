# The := operator.
def f(k: int) -> int:
    if (n := k * 2) > 5:
        return n
    return n + 1


def g(items: list[int]) -> int:
    total = 0
    i = 0
    while (v := items[i]) != 0:
        total += v
        i += 1
    return total


def h(n: int) -> int:
    r = 0
    while (n := n - 1) > 0:
        r += n
    return r


print(f(2), f(4), g([1, 2, 3, 0, 9]), h(5))
x = 1
print(x + (x := 5), x)
print((y := 3) * 2, y)
print([z := 4, z * 2])
flag = True
if flag and (w := 10) > 5:
    print('w', w)
if not flag or (u := 7) > 100:
    print('no')
else:
    print('u', u)
print(0 < (a := 5) < (b := 3) < 9)
print(a, b)
q = (r := 2) + (r := r + 1)
print(q, r)
print(len(s := 'abc'), s)
assert (t := 1) == 1
print(t)
(m := 9)
print(m)
print(f'{(e := 3)} {e}')
k2 = 0
for _ in range(3):
    if (c2 := k2) == 0:
        k2 = 5
    print(c2)
fv = 1.5
print((fv := 2) + 1)
print(fv)
