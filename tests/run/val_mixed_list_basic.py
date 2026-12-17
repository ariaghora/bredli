# item 6 (tagged runtime value): mixed list basic
items = [1, 'two', 3.0, None, True, [5, 6], (7, 8), {'k': 1}]
for it in items:
    print(repr(it), type(it).__name__)
print(len(items), items[1], items[-1], items[5])
print(3.0 in items, None in items, 'two' in items, 99 in items)
items.append('more')
print(len(items), items[-1])
print(items[1:4], items[::-1][0], items[::3])
