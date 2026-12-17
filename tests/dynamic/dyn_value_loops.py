# for loops and comprehensions over values of unknown type: lists, strs, tuples, dicts; membership and nested loops
things = [[1, 2, 3], "héllo", (4, 5), {"a": 1, "b": 2}, "", []]
for th in things:
    acc = []
    for el in th:
        acc.append(el)
    print(type(th).__name__, len(th), acc, [e for e in th], [str(e) for e in th if e])
rows = [[1, 2], [3], [], [4, 5, 6]]
total = 0
for row in rows:
    for cell in row:
        total += cell
print(total, [c * 2 for row in rows for c in row], sum(c for row in rows for c in row))
for k in things[3]:
    print(k, things[3][k])
for ch in things[1]:
    print(ch, ord(ch))
