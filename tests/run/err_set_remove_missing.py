# KeyError: 42 (remove of a missing element)
s: set[int] = {1, 2, 3}
s.discard(42)
print(s)
s.remove(42)
print('unreachable')
