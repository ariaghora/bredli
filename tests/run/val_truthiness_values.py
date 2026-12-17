# item 6 (tagged runtime value): truthiness values
vals = [0, 1, -1, '', 'a', [], [0], (), (0,), {}, {'k': 0}, None, 0.0, 2.5, True, False]
count = 0
for v in vals:
    if v:
        count += 1
        print('truthy', repr(v))
    else:
        print('falsy', repr(v))
print(count, len(vals))
print(not vals[0], not vals[1], not vals[3])
