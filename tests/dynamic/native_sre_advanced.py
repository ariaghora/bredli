# Native _sre core: nested REPEAT/MAX_UNTIL/MIN_UNTIL, zero-width repeats, deep backtracking,
# ATOMIC_GROUP, POSSESSIVE_REPEAT(_ONE), ASSERT/ASSERT_NOT lookahead & lookbehind, GROUPREF*/GROUPREF_EXISTS, and GC stress.
import _sre
import gc

SPECS = {
    "nested_rep": ("((a|b)+c)+", 32, [14, 4, 0, 2, 4294967295, 23, 24, 1, 4294967295, 17, 0, 23, 13, 1, 4294967295, 17, 2, 13, 5, 22, 97, 98, 0, 17, 3, 18, 16, 99, 17, 1, 18, 1], 2, {}, (None, None, None)),
    "nested_lazy": ("((a|b)+?c)+?", 32, [14, 4, 0, 2, 4294967295, 23, 24, 1, 4294967295, 17, 0, 23, 13, 1, 4294967295, 17, 2, 13, 5, 22, 97, 98, 0, 17, 3, 19, 16, 99, 17, 1, 19, 1], 2, {}, (None, None, None)),
    "zw1": ("(a*)*", 32, [14, 4, 0, 0, 4294967295, 23, 14, 0, 4294967295, 17, 0, 24, 6, 0, 4294967295, 16, 97, 1, 17, 1, 18, 1], 1, {}, (None, None)),
    "zw2": ("(a*)+", 32, [14, 4, 0, 0, 4294967295, 23, 14, 1, 4294967295, 17, 0, 24, 6, 0, 4294967295, 16, 97, 1, 17, 1, 18, 1], 1, {}, (None, None)),
    "zw3": ("(a|)*", 32, [14, 4, 0, 0, 4294967295, 23, 17, 0, 4294967295, 17, 0, 7, 5, 16, 97, 15, 5, 3, 15, 2, 0, 17, 1, 18, 1], 1, {}, (None, None)),
    "zw4": ("(|a)*", 32, [14, 4, 0, 0, 4294967295, 23, 17, 0, 4294967295, 17, 0, 7, 3, 15, 7, 5, 16, 97, 15, 2, 0, 17, 1, 18, 1], 1, {}, (None, None)),
    "zw5": ("(a*)*?", 32, [14, 4, 0, 0, 4294967295, 23, 14, 0, 4294967295, 17, 0, 24, 6, 0, 4294967295, 16, 97, 1, 17, 1, 19, 1], 1, {}, (None, None)),
    "deep_bt": ("(a+)+b", 32, [14, 4, 0, 2, 4294967295, 23, 14, 1, 4294967295, 17, 0, 24, 6, 1, 4294967295, 16, 97, 1, 17, 1, 18, 16, 98, 1], 1, {}, (None, None)),
    "atomic1": ("(?>a+|ab)c", 32, [14, 4, 0, 2, 4294967295, 27, 21, 7, 10, 24, 6, 1, 4294967295, 16, 97, 1, 15, 9, 7, 16, 97, 16, 98, 15, 2, 0, 1, 16, 99, 1], 0, {}, (None,)),
    "atomic2": ("(?>ab|a+)c", 32, [14, 4, 0, 2, 4294967295, 27, 21, 7, 7, 16, 97, 16, 98, 15, 12, 10, 24, 6, 1, 4294967295, 16, 97, 1, 15, 2, 0, 1, 16, 99, 1], 0, {}, (None,)),
    "poss_one": ("a++b", 32, [14, 4, 0, 2, 4294967295, 29, 6, 1, 4294967295, 16, 97, 1, 16, 98, 1], 0, {}, (None,)),
    "poss_rep": ("(?:ab)++c", 32, [14, 4, 0, 3, 4294967295, 28, 7, 1, 4294967295, 16, 97, 16, 98, 1, 16, 99, 1], 0, {}, (None,)),
    "poss_2_4": ("(?:ab){2,4}+ab", 32, [14, 4, 0, 6, 10, 28, 7, 2, 4, 16, 97, 16, 98, 1, 16, 97, 16, 98, 1], 0, {}, (None,)),
    "poss_0_0": ("(?:ab){0,0}+c", 32, [14, 4, 0, 1, 1, 28, 7, 0, 0, 16, 97, 16, 98, 1, 16, 99, 1], 0, {}, (None,)),
    "poss_zw": ("(?:a*)++b", 32, [14, 4, 0, 1, 4294967295, 28, 10, 1, 4294967295, 24, 6, 0, 4294967295, 16, 97, 1, 1, 16, 98, 1], 0, {}, (None,)),
    "la_pos": ("a(?=b)", 32, [14, 8, 1, 1, 1, 1, 1, 97, 0, 16, 97, 4, 5, 0, 16, 98, 1, 1], 0, {}, (None,)),
    "la_neg": ("a(?!b)", 32, [14, 8, 1, 1, 1, 1, 1, 97, 0, 16, 97, 5, 5, 0, 16, 98, 1, 1], 0, {}, (None,)),
    "lb_pos": ("(?<=ab)c", 32, [14, 4, 0, 1, 1, 4, 7, 2, 16, 97, 16, 98, 1, 16, 99, 1], 0, {}, (None,)),
    "lb_neg": ("(?<!ab)c", 32, [14, 4, 0, 1, 1, 5, 7, 2, 16, 97, 16, 98, 1, 16, 99, 1], 0, {}, (None,)),
    "lb_pos_1": ("(?<=a)b", 32, [14, 4, 0, 1, 1, 4, 5, 1, 16, 97, 1, 16, 98, 1], 0, {}, (None,)),
    "nested_assert": ("(?=(?!a)b)b", 32, [14, 4, 0, 1, 1, 4, 11, 0, 5, 5, 0, 16, 97, 1, 16, 98, 1, 16, 98, 1], 0, {}, (None,)),
    "assert_cap": ("(?=(a+))a+b", 32, [14, 4, 0, 2, 4294967295, 4, 14, 0, 17, 0, 24, 6, 1, 4294967295, 16, 97, 1, 17, 1, 1, 24, 6, 1, 4294967295, 16, 97, 1, 16, 98, 1], 1, {}, (None, None)),
    "assert_rollback": ("(?=(a+))b|a+b", 32, [14, 4, 0, 1, 4294967295, 7, 20, 4, 14, 0, 17, 0, 24, 6, 1, 4294967295, 16, 97, 1, 17, 1, 1, 16, 98, 15, 14, 12, 24, 6, 1, 4294967295, 16, 97, 1, 16, 98, 15, 2, 0, 1], 1, {}, (None, None)),
    "gref": ("(\\w+)\\s+\\1", 32, [14, 4, 0, 3, 4294967295, 17, 0, 24, 9, 1, 4294967295, 13, 4, 8, 14, 0, 1, 17, 1, 24, 9, 1, 4294967295, 13, 4, 8, 12, 0, 1, 11, 0, 1], 1, {}, (None, None)),
    "gref_ai": ("(\\w+)\\s+\\1", 258, [14, 4, 0, 3, 4294967295, 17, 0, 24, 9, 1, 4294967295, 13, 4, 8, 4, 0, 1, 17, 1, 24, 9, 1, 4294967295, 13, 4, 8, 2, 0, 1, 30, 0, 1], 1, {}, (None, None)),
    "gref_ui": ("(\\w+)\\s+\\1", 34, [14, 4, 0, 3, 4294967295, 17, 0, 24, 9, 1, 4294967295, 13, 4, 8, 14, 0, 1, 17, 1, 24, 9, 1, 4294967295, 13, 4, 8, 12, 0, 1, 38, 0, 1], 1, {}, (None, None)),
    "gref_empty": ("()(\\1)a", 32, [14, 4, 0, 1, 1, 17, 0, 17, 1, 17, 2, 11, 0, 17, 3, 16, 97, 1], 2, {}, (None, None, None)),
    "gref_unmatched": ("(a)?\\1", 32, [14, 4, 0, 1, 2, 23, 9, 0, 1, 17, 0, 16, 97, 17, 1, 18, 11, 0, 1], 1, {}, (None, None)),
    "gref_exists": ("(a)?(?(1)b|c)", 32, [14, 4, 0, 1, 2, 23, 9, 0, 1, 17, 0, 16, 97, 17, 1, 18, 12, 0, 6, 16, 98, 15, 3, 16, 99, 1], 1, {}, (None, None)),
    "gref_exists_empty": ("()?(?(1)a|b)", 32, [14, 4, 0, 1, 1, 23, 7, 0, 1, 17, 0, 17, 1, 18, 12, 0, 6, 16, 97, 15, 3, 16, 98, 1], 1, {}, (None, None)),
    "gref_exists_noelse": ("(a)?(?(1)b)", 32, [14, 4, 0, 0, 2, 23, 9, 0, 1, 17, 0, 16, 97, 17, 1, 18, 12, 0, 4, 16, 98, 1], 1, {}, (None, None)),
    "gc_pat": ("(?P<k>\\w+)=(?P<v>\\d+)", 32, [14, 4, 0, 3, 4294967295, 17, 0, 24, 9, 1, 4294967295, 13, 4, 8, 14, 0, 1, 17, 1, 16, 61, 17, 2, 24, 9, 1, 4294967295, 13, 4, 8, 10, 0, 1, 17, 3, 1], 2, {"k": 1, "v": 2}, (None, "k", "v")),
}

def mk(name):
    pat, fl, code, groups, gi, ig = SPECS[name]
    return _sre.compile(pat, fl, code, groups, gi, ig)

# 1. Nested repeats, zero-width, deep backtracking, atomic, possessive, assertions, backrefs
cases = [
    ("nested_rep", "abcaacbbc"),
    ("nested_lazy", "abcaacbbc"),
    ("zw1", "aa"),
    ("zw2", "aa"),
    ("zw3", "aa"),
    ("zw4", "aa"),
    ("zw5", "aa"),
    ("deep_bt", "a" * 16 + "c"),
    ("deep_bt", "a" * 16 + "b"),
    ("atomic1", "abc"),
    ("atomic1", "aaac"),
    ("atomic2", "abc"),
    ("poss_one", "aaab"),
    ("poss_one", "aaa"),
    ("poss_rep", "ababc"),
    ("poss_rep", "abab"),
    ("poss_2_4", "ababab"),
    ("poss_2_4", "ababababab"),
    ("poss_0_0", "c"),
    ("poss_0_0", "abc"),
    ("poss_zw", "aaab"),
    ("nested_assert", "b"),
    ("nested_assert", "a"),
    ("assert_cap", "aaab"),
    ("assert_rollback", "aaab"),
    ("gref", "hello hello"),
    ("gref", "hello world"),
    ("gref_ai", "Foo fOO"),
    ("gref_ui", "Café CAFÉ"),
    ("gref_ui", "k \u212a"),
    ("gref_ui", "S \u017f"),
    ("gref_empty", "a"),
    ("gref_unmatched", "aa"),
    ("gref_unmatched", "b"),
    ("gref_exists", "ab"),
    ("gref_exists", "c"),
    ("gref_exists", "ac"),
    ("gref_exists_empty", "a"),
    ("gref_exists_empty", "b"),
    ("gref_exists_noelse", "ab"),
    ("gref_exists_noelse", "a"),
    ("gref_exists_noelse", ""),
]
for name, s in cases:
    m = mk(name).match(s)
    print(name, repr(s), None if m is None else (m.span(), m.groups()))

# 2. Lookahead / lookbehind searches including across pos
for name, samples in [
    ("la_pos", ["ab", "ac", "xab"]),
    ("la_neg", ["ab", "ac", "a"]),
    ("lb_pos", ["abc", "xbc", "c"]),
    ("lb_neg", ["abc", "xbc", "c"]),
]:
    p = mk(name)
    print(name, [None if p.search(s) is None else p.search(s).span() for s in samples])
plb = mk("lb_pos_1")
print("lb_pos_boundary", plb.match("ab", 0), plb.match("ab", 1).span(), plb.search("ab", 1).span())

# 3. GC stress: live Pattern, Match, Scanner, finditer surviving gc.collect()
pg = mk("gc_pat")
it = pg.finditer("a=1 b=2 c=3 d=4")
sc = pg.scanner("x=10 y=20 z=30")
first_it = next(it)
first_sc = sc.search()
kept = []
for i in range(250):
    s = "key" + str(i) + "=" + str(i * 7)
    m = pg.search(s)
    if i % 50 == 0:
        gc.collect()
    kept.append((m.group("k"), m.group("v")))
gc.collect()
print("gc_stress", len(kept), kept[0], kept[-1], first_it.groupdict(), [x.groupdict() for x in it], first_sc.groupdict(), sc.search().groupdict(), sc.search().groupdict())
