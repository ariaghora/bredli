# codon_gap: data of unknown shape: nested dicts and lists with mixed values, walked recursively
data = {
    'name': 'root',
    'count': 3,
    'ratio': 0.5,
    'tags': ['a', 'b', 7, None],
    'child': {'name': 'kid', 'values': [1, 2, [3, 4, {'deep': 5}]], 'ok': True},
}


def walk(x, depth=0):
    pad = '  ' * depth
    if isinstance(x, dict):
        for k in x:
            print(pad + str(k) + ':')
            walk(x[k], depth + 1)
    elif isinstance(x, list):
        for e in x:
            walk(e, depth + 1)
    else:
        print(pad + repr(x) + ' ' + type(x).__name__)


def total(x):
    if isinstance(x, bool):
        return 0
    if isinstance(x, (int, float)):
        return x
    if isinstance(x, dict):
        return sum(total(v) for v in x.values())
    if isinstance(x, list):
        return sum(total(v) for v in x)
    return 0


walk(data)
print(total(data))
