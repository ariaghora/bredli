def pick(n):
    if n == 0:
        v = 1
    elif n == 1:
        v = 'one'
    elif n == 2:
        v = [1]
    else:
        v = None
    return v


for n in range(4):
    r = pick(n)
    print(n, repr(r), type(r).__name__, len(str(r)))
