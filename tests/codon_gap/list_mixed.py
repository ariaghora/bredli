# codon_gap: a list holding values of different types, no annotation
items = [1, 'two', 3.0, None, True, [5, 6]]
for it in items:
    print(repr(it), type(it).__name__)
items.append('more')
print(len(items), items[1], items[-1])
