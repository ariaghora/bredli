xs = [10, 20, 30]
e = enumerate(xs, 1)
print(next(e))
print(list(e))
r = reversed(xs)
print(next(r), list(r))
z = zip(xs, 'abc', (x for x in range(5)))
print(list(z))
def first(it):
    return next(it)
print(first(zip(xs, xs)))
for p in (enumerate(xs) if xs else zip(xs, xs)):
    print(p)
it = iter(xs)
print(next(it), list(it), next(it, 'end'))
s = iter('hey')
print(''.join(s))
d = iter({'a': 1, 'b': 2})
print(list(d))
