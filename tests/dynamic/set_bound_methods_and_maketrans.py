# Bound/unbound set & frozenset methods and str.maketrans / str.translate

s = {1, 2, 3}
u = s.union
inter = s.intersection
diff = s.difference
sdiff = s.symmetric_difference
print("bound_union:", sorted(u({3, 4}, [5])))
print("bound_inter:", sorted(inter({2, 3, 4}, [2, 3, 9])))
print("bound_diff:", sorted(diff({1}, [3])))
print("bound_sdiff:", sorted(sdiff({2, 3, 4})))
print("star_union:", sorted(s.union(*[{4, 5}, {5, 6}])))
print("pred:", s.issubset({1, 2, 3, 4}), s.issuperset({1, 2}), s.isdisjoint({7, 8}))
print("unbound:", sorted(set.union({1}, {2}, {3})))

fs = frozenset([10, 20])
print("fs_union:", type(fs.union([30])).__name__, sorted(fs.union([30])))
print("fs_inter:", sorted(fs.intersection([20, 40])))
print("fs_no_mut:", hasattr(fs, "add"), hasattr(fs, "update"), hasattr(fs, "discard"))

s2 = {1, 2, 3}
s2.intersection_update(*[{2, 3, 4}])
print("inter_upd:", sorted(s2))
s2.difference_update(*[{3}])
print("diff_upd:", sorted(s2))
s2.symmetric_difference_update({2, 9})
print("sdiff_upd:", sorted(s2))

# str.maketrans + str.translate
t1 = str.maketrans({"a": "X", 98: None, "c": 65})
print("mt1:", sorted(t1.items()), "abc!".translate(t1))
t2 = str.maketrans("aeiou", "12345", "xyz")
print("mt2:", "hello xyz world".translate(t2))
t3 = "".maketrans(dict.fromkeys("0123456789"))
print("mt3:", "a1b2c3".translate(t3))
t4 = str.maketrans("αβ", "AB", "γ")
print("mt4:", "αβγδ".translate(t4))

for fn in [
    lambda: str.maketrans(),
    lambda: str.maketrans(123),
    lambda: str.maketrans({"ab": 1}),
    lambda: str.maketrans({1.5: 1}),
    lambda: str.maketrans(1, "b"),
    lambda: str.maketrans("a", 1),
    lambda: str.maketrans("ab", "c"),
    lambda: str.maketrans("a", "b", 1),
]:
    try:
        fn()
    except Exception as e:
        print("err:", type(e).__name__, str(e))
