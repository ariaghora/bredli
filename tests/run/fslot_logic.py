# truthiness, and/or/not, conditions and while on floats holding ints or floats
x: float = 0
y: float = 0.0
z: float = 3
print(x or 2.5, y or 2.5, z or 2.5)
print(x and 7, y and 7, z and 7)
print(not x, not y, not z)
print(x or y, y or x, z and x, z and y)
if x:
    print('x true')
else:
    print('x false')
if z:
    print('z true')
n: float = 3
while n:
    print('n', n)
    n -= 1
print(n)
m: float = 2.0
while m:
    print('m', m)
    m -= 1
print(m)
print(z if z else 9, x if x else 9, y if y else 9.5)
print(1 if z else 2, 'yes' if x else 'no')
