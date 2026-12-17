# RuntimeError: Set changed size during iteration
s: set[int] = {1, 2, 3, 4}
for x in s:
    print(x)
    s.add(x + 100)
print('unreachable')
