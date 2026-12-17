cs = [[1, 2], 'héllo', (3, 4, 5), {'k': 1, 'j': 2}, []]
for c in cs:
    items = []
    for e in c:
        items.append(e)
    print(len(c), items, 'k' in c, len(items) == len(c))
