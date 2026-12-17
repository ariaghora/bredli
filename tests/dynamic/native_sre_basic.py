# Native _sre core: module constants/helpers, Pattern repr/eq/hash, match/prefixmatch/search/fullmatch/findall/finditer/split,
# INFO prefix/charset fast-paths, anchors, DOTALL/MULTILINE, empty-match must_advance, pos/endpos clamping, and errors.
import _sre

# 1. Module constants and helpers
print("consts", _sre.CODESIZE, _sre.MAGIC, _sre.MAXREPEAT, _sre.MAXGROUPS, _sre.getcodesize(), repr(_sre.copyright))
for cp in [-1, 0, 65, 90, 97, 122, 127, 128, 0x00C9, 0x0130, 0x017F, 0x0391, 0x0410, 0x212A, 0x10400, 0x10428, 0x10FFFF, 0x110000]:
    print("case", cp, _sre.ascii_tolower(cp), _sre.ascii_iscased(cp), _sre.unicode_tolower(cp), _sre.unicode_iscased(cp))
try:
    _sre.unicode_tolower(0xFFFFFFFF)
except OverflowError as e:
    print("overflow", type(e).__name__, e)

SPECS = {
    "lit": ("abc", 32, [14, 12, 3, 3, 3, 3, 3, 97, 98, 99, 0, 0, 0, 16, 97, 16, 98, 16, 99, 1], 0, {}, (None,)),
    "quant": ("a+b*c?", 32, [14, 4, 0, 1, 4294967295, 24, 6, 1, 4294967295, 16, 97, 1, 24, 6, 0, 4294967295, 16, 98, 1, 24, 6, 0, 1, 16, 99, 1, 1], 0, {}, (None,)),
    "lazy": ("a+?b", 32, [14, 4, 0, 2, 4294967295, 26, 6, 1, 4294967295, 16, 97, 1, 16, 98, 1], 0, {}, (None,)),
    "dot": ("a.b", 32, [14, 8, 1, 3, 3, 1, 1, 97, 0, 16, 97, 2, 16, 98, 1], 0, {}, (None,)),
    "dotall": ("a.b", 48, [14, 8, 1, 3, 3, 1, 1, 97, 0, 16, 97, 3, 16, 98, 1], 0, {}, (None,)),
    "mline": ("^a|b$", 40, [14, 4, 0, 1, 1, 7, 7, 6, 1, 16, 97, 15, 9, 7, 16, 98, 6, 6, 15, 2, 0, 1], 0, {}, (None,)),
    "wb": ("\\bword\\b", 32, [14, 4, 0, 4, 4, 6, 10, 16, 119, 16, 111, 16, 114, 16, 100, 6, 10, 1], 0, {}, (None,)),
    "astar": ("a*", 32, [14, 4, 0, 0, 4294967295, 24, 6, 0, 4294967295, 16, 97, 1, 1], 0, {}, (None,)),
    "alt_empty": ("(|a)", 32, [14, 4, 0, 0, 1, 17, 0, 7, 3, 15, 7, 5, 16, 97, 15, 2, 0, 17, 1, 1], 1, {}, (None, None)),
    "aq": ("a?", 32, [14, 4, 0, 0, 1, 24, 6, 0, 1, 16, 97, 1, 1], 0, {}, (None,)),
    "wb_only": ("\\b", 32, [14, 4, 0, 0, 0, 6, 10, 1], 0, {}, (None,)),
    "cset_info": ("[xyz]\\d+", 32, [14, 8, 4, 2, 4294967295, 22, 120, 122, 0, 13, 5, 22, 120, 122, 0, 24, 9, 1, 4294967295, 13, 4, 8, 10, 0, 1, 1], 0, {}, (None,)),
    "empty": ("", 32, [14, 4, 0, 0, 0, 1], 0, {}, (None,)),
    "split_grp": ("(a)|(c)", 32, [14, 4, 0, 1, 1, 7, 9, 17, 0, 16, 97, 17, 1, 15, 11, 9, 17, 2, 16, 99, 17, 3, 15, 2, 0, 1], 2, {}, (None, None, None)),
    "words": ("\\w+", 32, [14, 4, 0, 1, 4294967295, 24, 9, 1, 4294967295, 13, 4, 8, 14, 0, 1, 1], 0, {}, (None,)),
}

def mk(name):
    pat, fl, code, groups, gi, ig = SPECS[name]
    return _sre.compile(pat, fl, code, groups, gi, ig)

# 2. Pattern repr, eq, hash, attributes
p1 = mk("lit")
p2 = mk("lit")
p3 = mk("dot")
print("pat_attrs", repr(p1), p1.pattern, p1.flags, p1.groups, repr(p1.groupindex), p1 == p2, p1 != p2, p1 == p3, p1 == "abc", hash(p1) == hash(p2))
for fl in [0, 2, 4, 8, 16, 32, 64, 128, 256, 512, 290, 544]:
    pf = _sre.compile("x", fl, [16, 120, 1], 0, {}, (None,))
    print("flag_repr", fl, repr(pf))
p_long = _sre.compile("a" * 250, 32, [16, 97, 1], 0, {}, (None,))
print("long_pat_repr", repr(p_long))
p_none1 = _sre.compile(None, 0, [16, 97, 1], 0, {}, (None,))
p_none2 = _sre.compile(None, 0, [16, 98, 1], 0, {}, (None,))
p_none3 = _sre.compile(None, 0, [16, 97, 1], 0, {}, (None,))
print("none_pat", repr(p_none1), p_none1.pattern, p_none1 == p_none2, p_none1 == p_none3, p_none1.match("ab").span(), p_none1.match(b"ab").span())

# 3. Core matching ops
for name, samples in [
    ("lit", ["abc", "xxabcyy", "ab", ""]),
    ("quant", ["aaabbc", "ac", "a", "b"]),
    ("lazy", ["aaab", "ab", "b"]),
    ("dot", ["axb", "a\nb"]),
    ("dotall", ["axb", "a\nb"]),
    ("mline", ["a\nb\nc", "xb\na"]),
    ("wb", ["word", "a word here", "sword", "wordy"]),
    ("cset_info", ["x12 y34 z5 a9", "nope"]),
]:
    p = mk(name)
    for s in samples:
        m = p.match(s)
        pm = p.prefixmatch(s)
        ms = p.search(s)
        mf = p.fullmatch(s)
        print(name, repr(s),
              None if m is None else m.span(),
              None if pm is None else pm.span(),
              None if ms is None else ms.span(),
              None if mf is None else mf.span(),
              p.findall(s))

# 4. Empty matches & must_advance across findall, finditer, split, subn
for name, s in [("astar", "aba"), ("alt_empty", "a"), ("aq", "ab"), ("wb_only", "a b")]:
    p = mk(name)
    print("zw", name, p.findall(s), [m.span() for m in p.finditer(s)], p.split(s), p.subn("-", s))

# 5. Split with maxsplit & capturing groups
ps = mk("split_grp")
print("split_grp", ps.split("bac"), ps.split("bac", 1), ps.split("bac", -1), ps.split("bac", 0))

# 6. pos / endpos clamping and finditer Match.pos/endpos
pw = mk("words")
print("fi_pos", [(m.span(), m.pos, m.endpos) for m in pw.finditer("aa bb cc", 1, 7)])
pl = mk("lit")
print("clamp", pl.search("abc", -5).span(), pl.search("abc", -5).pos, pl.search("abc", 100), pl.search("abc", 2, 1), pl.search("abc", 0, -1))
pe = mk("empty")
print("empty_pos", pe.search("abc", 0, 0).span(), pe.search("abc", 5).span(), pe.search("abc", 3).span())

# 7. _sre.template & compile validation errors
t = _sre.template(p1, ["hello"])
print("template_ok", t is not None)
try:
    _sre.compile("", 0, [], 0, {}, ())
except RuntimeError as e:
    print("empty_code", type(e).__name__, e)
try:
    _sre.compile("a", 0, [16, 97, 1], 0, None, ())
except TypeError as e:
    print("bad_gi", type(e).__name__, e)
