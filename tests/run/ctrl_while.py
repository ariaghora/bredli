# while loops with break, continue, conditions on ints and a counter
n: int = 0
while n < 5:
    print('n', n)
    n += 1
print('after', n)
k: int = 10
while k > 0:
    k -= 3
    if k == 4:
        continue
    print('k', k)
while True:
    n += 1
    if n > 8:
        break
print('n', n)
total: int = 0
i: int = 0
while i < 100:
    i += 1
    if i % 2 == 1:
        continue
    if i > 20:
        break
    total += i
print(total, i)
m: int = 5
while m:
    m -= 1
print('m', m)
while False:
    print('never')
z: int = 0
while z < 3:
    z += 1
else_marker: int = z
print(else_marker)
