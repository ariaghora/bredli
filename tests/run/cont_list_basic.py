# list: literals, indexing (positive and negative), len, append, in, item assignment, augmented item assignment
xs: list[int] = [10, 20, 30]
print(xs)
print(len(xs), xs[0], xs[1], xs[2], xs[-1], xs[-3])
xs.append(40)
xs.append(50)
print(xs, len(xs))
xs[0] = 11
xs[-1] = 55
xs[2] += 5
xs[1] *= 2
print(xs)
print(20 in xs, 40 in xs, 41 in xs, 41 not in xs, 40 not in xs)
empty: list[int] = []
print(empty, len(empty), 1 in empty)
if xs:
    print("non-empty")
if not empty:
    print("empty")
i = 3
print(xs[i], xs[i - 4], xs[len(xs) - 1])
total = 0
for k in range(len(xs)):
    total += xs[k]
print(total)
