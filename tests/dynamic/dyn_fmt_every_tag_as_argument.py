# one format, many kinds of value as its single argument (and inside a tuple)
vals = [1, -2, 2.5, True, None, 'str', [1, 'a'], (1, 'a'), {'k': 1}]
for v in vals:
    print('%s' % (v,), '%r' % (v,))
for v in vals:
    if isinstance(v, (int, float)):
        print('%s|%5.1f' % (v, v))
    if isinstance(v, int):
        print('%d|%x|%c' % (v, v, 65 + v) if v >= 0 else '%d' % v)
print('%s' % vals[6], '%s' % vals[8])
print('abc' % vals[6], 'abc' % vals[8])
print('%s' % vals[7:8], '%s' % (vals[7],))
