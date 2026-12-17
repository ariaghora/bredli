vs = [[1, 2, 3, 4, 5], 'abc', (1, 2), {1: 2}]
v = vs[0]
v[1:3] = (7, 8, 9)
print(v)
v[::2] = 'xyz'
print(v)
v[1:3] = {5: 6}
print(v)
del v[::2]
print(v)
for t in vs[1:3]:
    try:
        t[0:1] = [1]
    except TypeError as e:
        print('TypeError', e)
    try:
        del t[0:1]
    except TypeError as e:
        print('TypeError', e)
try:
    v[1:2] = 5
except TypeError as e:
    print('TypeError', e)
try:
    v[::0] = [1]
except ValueError as e:
    print('ValueError', e)
k = vs[1]
try:
    v[k:] = [1]
except TypeError as e:
    print('TypeError', e)
v[1:2] += [0, 0]
print(v)
