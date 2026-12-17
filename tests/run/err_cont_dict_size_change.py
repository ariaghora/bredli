# RuntimeError: dictionary changed size during iteration
d: dict[int, int] = {1: 1, 2: 2, 3: 3}
for k in d:
    print(k)
    if k == 2:
        d[k + 10] = 0
print("unreachable")
