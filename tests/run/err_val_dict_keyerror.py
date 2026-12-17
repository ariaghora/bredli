# item 6 (tagged runtime value): dict keyerror (error exit)
d = {1: 'a', 'b': [2], (3, 4): None}
print(d[1], d['b'], d[(3, 4)])
print(d['zzz'])
print('unreachable')
