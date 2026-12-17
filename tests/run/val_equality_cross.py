# item 6 (tagged runtime value): equality cross
vals = [1, 1.0, True, 'a', None, [1], (1,), 0, False, 0.0]
for i in range(len(vals)):
    row = ''
    for j in range(len(vals)):
        row += '1' if vals[i] == vals[j] else '0'
    print(row)
