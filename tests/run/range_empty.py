# ranges that produce no iterations
count: int = 0
for i in range(0):
    count += 1
for i in range(-3):
    count += 1
for i in range(5, 5):
    count += 1
for i in range(5, 0):
    count += 1
for i in range(0, 5, -1):
    count += 1
for i in range(-5, -10):
    count += 1
for i in range(1, 10, -2):
    count += 1
for i in range(-1, -2, 1):
    count += 1
for i in range(0, 0, 1):
    count += 1
print('iterations', count)
n: int = 0
for i in range(n):
    print('never')
m: int = -7
for i in range(m):
    print('never')
for i in range(m, m):
    print('never')
print('done')
