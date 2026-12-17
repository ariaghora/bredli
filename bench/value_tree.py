# mixed-type code: build a nested list/dict document and walk it with isinstance, recursion and tagged values
def count(x):
    if isinstance(x, list):
        n = 0
        for e in x:
            n += count(e)
        return n
    if isinstance(x, dict):
        n = 0
        for k in x:
            n += count(x[k])
        return n
    return 1


def weight(x):
    if isinstance(x, list):
        w = 0
        for e in x:
            w += weight(e)
        return w
    if isinstance(x, dict):
        w = 0
        for k in x:
            w += weight(x[k])
        return w
    if isinstance(x, str):
        return len(x)
    if x is None:
        return 0
    return x


def build(d, seed):
    if d == 0:
        if seed % 3 == 0:
            return seed
        if seed % 3 == 1:
            return seed * 0.5
        return 'v' + str(seed)
    if d % 2 == 0:
        return [build(d - 1, seed * 3 + k) for k in range(4)]
    return {'a': build(d - 1, seed * 2), 'b': build(d - 1, seed * 2 + 1), 'c': None}


doc = build(12, 1)
print(count(doc), weight(doc))
n = 0
for r in range(16):
    n += count(doc)
print(n)
