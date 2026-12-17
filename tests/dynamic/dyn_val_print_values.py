vals = [1, 'two', 3.0, None, [4], (5,), {'six': 6}, True]
for v in vals:
    print(v)
print(vals[0], vals[1], vals[2], vals[3])
print(vals[4], vals[5], vals[6], vals[7], sep=' | ')
print(vals[1], vals[2], sep='')
print(vals[0], vals[4], end='<end>\n')
print(vals[3])
print()
