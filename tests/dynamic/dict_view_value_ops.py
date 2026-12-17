# keys() / items() / values() views that come out of a Value (a bound method called through a list element): | & - ^ give sets (the other
# operand is any iterable), < <= > >= compare as sets, == != already did, and values() views have none of them. Before, `|` aborted with
# NotImplementedError and the others raised TypeError where CPython answers.
d0 = {1: 10, 2: 20, 3: 30}
d1 = {2: 20, 3: 99, 4: 40}
d2 = {1: 10, 2: 20}
d3 = {7: [1]}
ds = [d0, d1, d2, {}, d3, "x"]


def binop(op, a, b):
    if op == 0:
        return a | b
    if op == 1:
        return a & b
    if op == 2:
        return a - b
    if op == 3:
        return a ^ b
    if op == 4:
        return a < b
    if op == 5:
        return a <= b
    if op == 6:
        return a > b
    return a >= b


getters = []
for i in range(5):
    getters.append(ds[i].keys)
for i in range(5):
    getters.append(ds[i].items)
getters.append(ds[0].values)
getters.append(ds[1].values)
operands = [g() for g in getters]
nviews = len(operands)
operands.extend([{2, 3, 4}, frozenset({1, 2}), [2, 3], (3,), d1, 5, None, [1, 2], {(2, 20), (9, 9)}])

count = 0
for op in range(8):
    for i in range(len(operands)):
        for j in range(len(operands)):
            if i >= nviews and j >= nviews:
                continue
            try:
                print(op, i, j, binop(op, operands[i], operands[j]))
            except TypeError as e:
                print(op, i, j, "TypeError", e)
            count += 1
print(count)

# the in-place forms rebind to the new set, since a set's own |= does not take a view
k = operands[0]
it = operands[5]
s = [{1, 5}][0]
t = s
s |= k
print(s, t)
s &= it
print(s)
s -= operands[1]
print(s)
s ^= operands[1]
print(s)
u = operands[0]
u |= {99}
print(u, operands[0])
u = operands[0]
u &= {1, 2}
print(u)
u = operands[0]
u -= {1}
print(u)
u = operands[0]
u ^= {1, 50}
print(u)
