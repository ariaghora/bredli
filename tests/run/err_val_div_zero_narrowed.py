# item 6 (tagged runtime value): div zero narrowed (error exit)
items = [4, 'x', 0, 2.5]
for x in items:
    if isinstance(x, int):
        print(10 // x)
    else:
        print('skip', repr(x))
print('unreachable')
