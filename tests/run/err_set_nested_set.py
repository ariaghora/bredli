# TypeError: cannot use 'set' as a set element (unhashable type: 'set')
inner: set[int] = {1}
outer = {frozenset({1}), 2}
print(len(outer))
outer2 = {inner, 3}
print(outer2)
