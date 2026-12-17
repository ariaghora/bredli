# <<= on ints, with constant and variable counts
x: int = 1
for i in range(62):
    x <<= 1
print(x)
y: int = 3
y <<= 4
print(y)
n: int = 10
y <<= n
print(y)
z: int = -1
z <<= 63
print(z)
w: int = 0
w <<= 100
print(w)
v: int = 1
for i in range(0, 28, 9):
    v <<= i
    print(i, v)
u: int = 5
u <<= 0
print(u)
