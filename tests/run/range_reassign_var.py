# assigning to the loop variable inside the body does not change iteration
for i in range(5):
    print('start', i)
    i = i * 10
    print('end', i)
print('after', i)
total: int = 0
for i in range(1, 6):
    i += 100
    total += i
print(total)
for i in range(3):
    for j in range(3):
        j = 7
        i = -1
        print(i, j)
print(i, j)
for i in range(0, 10, 2):
    i -= 1
    print(i, end=' ')
print()
for i in range(3):
    i = 0
print(i)
