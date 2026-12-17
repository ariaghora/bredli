# item 6 (tagged runtime value): str index (error exit)
items = ['abc', [1, 2], 'de']
print(items[0][2], items[1][1], items[2][-1])
print(items[2][2])
print('unreachable')
