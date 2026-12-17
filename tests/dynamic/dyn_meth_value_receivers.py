# the str / list / dict / tuple methods of the runtime on receivers of unknown type (list elements, loop variables, untyped parameters)
items = ['  Hello World  ', 'abc', 'x1', '']
for it in items:
    print(it.strip().lower().split(), it.isalpha(), it.isdigit(), it.title(), it.find('o'), it.center(20, '-'), it.startswith(' '))
print(items[0].split(maxsplit=1), items[0].rsplit(maxsplit=1), items[0].splitlines(keepends=True), 'a\tb'.expandtabs(tabsize=4))

lists = [[3, 1, 2], [5, 4], []]
for lst in lists:
    lst.sort()
    lst.reverse()
    lst.append(0)
    lst.insert(0, 9)
    print(lst, lst.index(9), lst.count(0), lst.copy())
    lst.sort(key=lambda v: -v, reverse=True)
    print(lst, lst.pop())
    lst.extend([7])
    lst.remove(7)
    lst.clear()
    print(lst)

ds = [{'a': 1}, {'b': 2}]
for d in ds:
    d.update({'z': 0})
    print(d.get('z'), d.pop('z'), d.setdefault('q', 5), d, d.copy(), d.popitem())

tups = [(1, 2, 2), ('a', 'b')]
for t in tups:
    print(t.count(2), t.index(t[0]))


def describe(x, sep):
    return sep.join([x.strip(), x.upper(), x.replace('a', 'b')])


print(describe(' banana ', '|'), describe('a', '-'))

words = 'the quick brown fox'.split()
print([w.capitalize() for w in words], [w.swapcase() for w in words], sorted(words), words[0].zfill(6), words[1].partition('u'))
mixed = [1, 'x', [2], {'k': 'v'}]
print(mixed[1].upper(), mixed[2].index(2), mixed[3].get('k'), mixed[1].casefold(), mixed[1].isidentifier())
