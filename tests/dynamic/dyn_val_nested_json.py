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


def depth(x):
    if isinstance(x, list):
        best = 0
        for e in x:
            if depth(e) > best:
                best = depth(e)
        return best + 1
    if isinstance(x, dict):
        best = 0
        for k in x:
            if depth(x[k]) > best:
                best = depth(x[k])
        return best + 1
    return 0


doc = {'a': [1, 2, {'b': [3, [4, 5]], 'c': None}], 'd': 'text', 'e': {'f': {'g': 1.5}}}
print(count(doc), depth(doc), count([]), depth([[]]), count('x'))
