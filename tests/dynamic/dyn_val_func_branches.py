def f(n):
    if n == 0:
        return 1
    if n == 1:
        return 'one'
    if n == 2:
        return [n, n]
    if n == 3:
        return None
    if n == 4:
        return 2.5
    return (n,)


res = []
for i in range(7):
    res.append(f(i))
print(res)
for r in res:
    print(type(r).__name__, r is None, bool(r))
print(f(0) + 1, f(1) + '!', f(2) + [0], f(4) * 2, f(5) + (9,))
