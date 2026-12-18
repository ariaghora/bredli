# itertools.combinations, combinations_with_replacement, zip_longest, and groupby
import itertools

# combinations
print("comb:", list(itertools.combinations("ABCD", 2)))
print("comb_r0:", list(itertools.combinations("ABC", 0)))
print("comb_gt:", list(itertools.combinations("AB", 3)))
print("comb_kw:", list(itertools.combinations(iterable=[1, 2, 3], r=2)))
try:
    itertools.combinations("AB", -1)
except ValueError as e:
    print("comb_neg:", str(e))

# combinations_with_replacement
print("cwr:", list(itertools.combinations_with_replacement("ABC", 2)))
print("cwr_r0:", list(itertools.combinations_with_replacement("ABC", 0)))
print("cwr_empty0:", list(itertools.combinations_with_replacement("", 0)))
print("cwr_empty2:", list(itertools.combinations_with_replacement("", 2)))
print("cwr_kw:", list(itertools.combinations_with_replacement(iterable=[1, 2], r=3)))
try:
    itertools.combinations_with_replacement("AB", -1)
except ValueError as e:
    print("cwr_neg:", str(e))

# zip_longest
print("zipl:", list(itertools.zip_longest("ABCD", "xy", fillvalue="-")))
print("zipl_def:", list(itertools.zip_longest([1, 2], [3, 4, 5])))
print("zipl_0:", list(itertools.zip_longest()))
print("zipl_1:", list(itertools.zip_longest([10, 20])))
print("zipl_iter:", list(itertools.zip_longest(iter([1, 2, 3]), iter([4]), fillvalue=0)))

# groupby
data = "AAAABBBCCDAABBB"
print("gb_plain:", [(k, list(g)) for k, g in itertools.groupby(data)])
words = ["ant", "ape", "bat", "bee", "cat"]
print("gb_key:", [(k, list(g)) for k, g in itertools.groupby(words, key=lambda w: w[0])])
print("gb_none:", [(k, list(g)) for k, g in itertools.groupby([1, 1, 2, 2], key=None)])
print("gb_empty:", [(k, list(g)) for k, g in itertools.groupby([])])

# stale grouper exhaustion
groups = []
for k, g in itertools.groupby("AAABBB"):
    groups.append((k, g))
print("gb_stale:", [(k, list(g)) for k, g in groups])

# partial consumption + skipping
it = itertools.groupby("AAABBBCC")
k1, g1 = next(it)
first_a = next(g1)
k2, g2 = next(it)
print("gb_skip:", k1, first_a, list(g1), k2, list(g2))
