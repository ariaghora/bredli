# sets of strings: the order is CPython's only with PYTHONHASHSEED=0 (canopy's str hash is siphash13 with a zero key)
words = ['apple', 'banana', 'cherry', 'date', 'elder', 'fig', 'grape', 'apple']
s = set(words)
print(s, len(s))
t = set()
for w in words:
    t.add(w + 'x')
print(t)
print(set('hello world'), set('mississippi'))
print({w for w in words if len(w) > 3})
print(frozenset(w.upper() for w in words))
print(set(['é', '日本', 'a', '😀', 'bb']))
print(s & {'fig', 'date', 'zzz'}, s - {'fig'}, s | {'kiwi'}, s ^ {'kiwi', 'fig'})
big = set()
for i in range(60):
    big.add('item' + str(i))
print(big)
for i in range(0, 60, 3):
    big.discard('item' + str(i))
print(big)
print(sorted(big)[:5], len(big))
print({(w, len(w)) for w in words})
