# set operators, in-place operators, comparisons and the methods that build a new set
a: set[int] = {1, 2, 3, 4, 5}
b: set[int] = {4, 5, 6, 7}
print(a | b, a & b, a - b, b - a, a ^ b)
print(a.union(b), a.intersection(b), a.difference(b), a.symmetric_difference(b))
print(a.union([10, 11], {12}), a.intersection(list(range(3, 9))), a.difference([1], [2]))
print(a <= b, a < a, a <= a, {1, 2} < a, a > {1, 2}, a >= {1, 2, 3, 4, 5}, {1} >= a)
print(a.issubset(b), {4, 5}.issubset(b), a.issuperset({1, 2}), a.isdisjoint({9}), a.isdisjoint(b))
print(a.issubset([1, 2, 3, 4, 5, 6]), a.isdisjoint([7, 8]))
c = a.copy()
c |= {100}
print(a, c)
d = set(a)
d &= b
print(d)
d = set(a)
d -= b
print(d)
d = set(a)
d ^= b
print(d)
e = {1, 2, 3}
alias = e
e |= {4}
print(alias, e == alias)
alias.add(50)
print(e)
e.update([7, 8], {9})
print(e)
e.intersection_update({1, 2, 7, 100})
print(e)
e.difference_update([1])
print(e)
e.symmetric_difference_update({2, 3})
print(e)
big1 = set(range(0, 100, 3))
big2 = set(range(0, 100, 5))
print(big1 & big2)
print(big1 | big2)
print(big1 - big2)
print(big1 ^ big2)
big1 &= big2
print(big1, len(big1))
small = {1}
large = set(range(200))
print(small & large, large & small, small | large == large, len(large - small))
print(large - {5}, len(large ^ {500}))
