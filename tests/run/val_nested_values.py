# item 6 (tagged runtime value): nested values
rows = [[1, 'a', [2.5]], [2, 'b', {'k': (1, 2)}]]
for row in rows:
    print(repr(row), len(row))
print(rows[0][2], rows[1][2], rows[1][0])
rows[0][1] = 'changed'
rows[1].append(None)
print(rows)
print(len(rows[1]))
