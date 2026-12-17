# augmented assignment with every operator on ints
x: int = 10
x += 5
print(x)
x -= 3
print(x)
x *= 4
print(x)
x //= 5
print(x)
x %= 7
print(x)
x **= 3
print(x)
x //= 2
print(x)
x -= 100
print(x)
x //= 7
print(x)
x %= 5
print(x)
y: int = -17
y //= 5
print(y)
y = -17
y %= 5
print(y)
y = 17
y //= -5
print(y)
y = 17
y %= -5
print(y)
y = 2
y **= 10
print(y)
y **= 0
print(y)
z: int = 1
for i in range(1, 11):
    z *= i
    z += 1
print(z)
w: int = 5
w += w
w *= w
w -= w
print(w)
b: int = 7
b += True
b *= False + 2
print(b)
