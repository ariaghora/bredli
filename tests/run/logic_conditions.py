# if and while conditions on non-bool values: ints, strs, floats, and/or mixes
n: int = 3
while n:
    print('count', n)
    n -= 1
if 0:
    print('no')
elif 5:
    print('five')
if '':
    print('no')
elif 'x':
    print('x truthy')
if 0.0:
    print('no')
elif 0.25:
    print('0.25 truthy')
if -0.0:
    print('no')
else:
    print('neg zero falsy')
x: int = 0
y: int = 6
if x or y:
    print('x or y')
if x and y:
    print('no')
else:
    print('not x and y')
if y and not x:
    print('y and not x')
name: str = ''
if not name:
    print('empty name')
name += 'bob'
if name:
    print('name', name)
f: float = 1.0
while f:
    print('f', f)
    f = f - 0.5
k: int = 20
while k % 7:
    k += 1
print(k)
