# the arguments of a formatting come from containers of mixed type
items = ['%d', 5, '%s!', 2.5, '%r', None, '%5.2f', True]
for k in range(0, len(items), 2):
    print(items[k] % items[k + 1])
rows = [('%s=%d', ('a', 1)), ('%s=%d', ('b', 2)), ('[%s]', 'single'), ('%s', ('in', 'tuple'))] if False else [('%s=%d', ('a', 1)), ('%s=%d', ('b', 2))]
for row in rows:
    print(row[0] % row[1])
mixed = ['%(a)s-%(b)d', {'a': 'x', 'b': 3}, 7, 'q']
print(mixed[0] % mixed[1])
fmts = {'one': '%d', 'two': '%d,%d'}
print(fmts['one'] % 1, fmts['two'] % (1, 2))
