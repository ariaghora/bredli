# numeric widening: int then float, bool then int then float, accumulators that become floats mid-loop
x = 1
print(x, type(x).__name__)
x = x / 2
print(x, type(x).__name__)
x = 3
x = x * 2
print(x, type(x).__name__)
x = 0.1
x = x + 0.2
print(x)
b = True
print(b, type(b).__name__)
b = b + 1
print(b, type(b).__name__)
b = b / 4
print(b, type(b).__name__)
n = 5
n = n * 1.0 if n > 3 else n
print(n, type(n).__name__)
acc = 0
for i in range(5):
    if i % 2 == 0:
        acc = acc + i
    else:
        acc = acc + i / 2
    print(acc, type(acc).__name__)
for i in range(3):
    acc = i > 0
    print(acc, type(acc).__name__)
q = 10
q //= 3
q += 0.5
q = q * 2
print(q, type(q).__name__, int(q))
