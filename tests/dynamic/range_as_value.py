# range(...) as a value: stored, printed, indexed, iterated, compared, its length and type
r = range(3)
s = range(1, 10, 3)
print(r, s, list(r), list(s), r[1], s[-1], len(s), 4 in s, 5 in s, type(r).__name__)
print(r == range(3), r == s, list(reversed(s)))
for i in range(2, 0, -1):
    print(i)
print(list(iter(range(2))), sum(r), max(s))
