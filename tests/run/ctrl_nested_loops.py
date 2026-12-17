# nested loops with break and continue in inner and outer loops
for i in range(4):
    for j in range(4):
        if j == 2:
            continue
        if j == 3:
            break
        print('a', i, j)
print('---')
found: bool = False
for i in range(1, 10):
    for j in range(1, 10):
        if i * j == 42:
            found = True
            break
    if found:
        print('found', i, j)
        break
print('---')
count: int = 0
for i in range(6):
    if i % 2 == 0:
        continue
    for j in range(6):
        if j > i:
            break
        if (i + j) % 3 == 0:
            continue
        count += 1
        print('b', i, j)
print('count', count)
print('---')
i = 0
while i < 5:
    i += 1
    j = 0
    while True:
        j += 1
        if j > i:
            break
        if j == 2:
            continue
        print('c', i, j)
