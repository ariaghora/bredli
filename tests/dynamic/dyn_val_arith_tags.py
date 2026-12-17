nums = [7, 2.5, True, -3, 0.5, False]
for a in nums:
    s = []
    d = []
    m = []
    for b in nums:
        s.append(a + b)
        d.append(a - b)
        m.append(a * b)
    print(s)
    print(d)
    print(m)
for a in nums:
    q = []
    f = []
    r = []
    for b in nums:
        if b != 0:
            q.append(a / b)
            f.append(a // b)
            r.append(a % b)
    print(q)
    print(f)
    print(r)
