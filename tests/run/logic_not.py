# not on ints, strs, floats, bools; double negation; combined with comparisons
print(not 0, not 1, not -1, not 100)
print(not '', not 'a', not ' ', not '0')
print(not 0.0, not 1.5, not -0.0, not -2.5)
print(not True, not False)
print(not not 0, not not 5, not not '', not not 'x', not not 0.0, not not 0.5)
print(not not not 1)
one: int = 1
print(not one == 2, not 1 < 2, not (1 < 2 < 3))
print(not 3 > 2 or 1)
x: int = 4
print(not x, not x - 4, not (x - 4), not x % 2, not x % 3)
print(not x and not 0, not x or not 0)
print((not x) + 1, (not x) == False, (not 0) == True)
b: bool = not x
print(b, not b)
s: str = ''
print(not s, not (s + 'a'), not len(s), not len(s + 'a'))
