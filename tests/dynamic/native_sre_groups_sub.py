# Native _sre core: named/numbered groups, Match API, expand/sub/subn (templates & callables), kwargs, Scanner, and errors.
import _sre

SPECS = {
    "named_opt": ("(?P<w>\\w+)-(?P<n>\\d+)(?:-(?P<opt>x))?", 32, [14, 4, 0, 3, 4294967295, 17, 0, 24, 9, 1, 4294967295, 13, 4, 8, 14, 0, 1, 17, 1, 16, 45, 17, 2, 24, 9, 1, 4294967295, 13, 4, 8, 10, 0, 1, 17, 3, 23, 11, 0, 1, 16, 45, 17, 4, 16, 120, 17, 5, 18, 1], 3, {"w": 1, "n": 2, "opt": 3}, (None, "w", "n", "opt")),
    "two_grp": ("(a)(b)", 32, [14, 10, 1, 2, 2, 2, 0, 97, 98, 0, 0, 17, 0, 16, 97, 17, 1, 17, 2, 16, 98, 17, 3, 1], 2, {}, (None, None, None)),
    "long_a": ("a+", 32, [14, 4, 0, 1, 4294967295, 24, 6, 1, 4294967295, 16, 97, 1, 1], 0, {}, (None,)),
    "tok": ("(?P<NUM>\\d+)|(?P<ID>[a-zA-Z_]\\w*)|(?P<WS>\\s+)", 32, [14, 4, 0, 1, 4294967295, 7, 17, 17, 0, 24, 9, 1, 4294967295, 13, 4, 8, 10, 0, 1, 17, 1, 15, 48, 29, 17, 2, 13, 11, 9, 0, 0, 2281701374, 134217726, 0, 0, 0, 0, 0, 24, 9, 0, 4294967295, 13, 4, 8, 14, 0, 1, 17, 3, 15, 19, 17, 17, 4, 24, 9, 1, 4294967295, 13, 4, 8, 12, 0, 1, 17, 5, 15, 2, 0, 1], 3, {"NUM": 1, "ID": 2, "WS": 3}, (None, "NUM", "ID", "WS")),
    "astar": ("a*", 32, [14, 4, 0, 0, 4294967295, 24, 6, 0, 4294967295, 16, 97, 1, 1], 0, {}, (None,)),
    "lit_a": ("a", 32, [14, 8, 3, 1, 1, 1, 1, 97, 0, 16, 97, 1], 0, {}, (None,)),
}

def mk(name):
    pat, fl, code, groups, gi, ig = SPECS[name]
    return _sre.compile(pat, fl, code, groups, gi, ig)

# 1. Match attributes, group(), groups(), groupdict(), start/end/span, __getitem__, __bool__, __repr__
p = mk("named_opt")
print("gi_proxy", repr(p.groupindex))
try:
    p.groupindex["z"] = 9
except TypeError as e:
    print("gi_ro", type(e).__name__, e)

m1 = p.search("xx foo-42 yy")
m2 = p.search("xx bar-9-x yy")
for label, m in [("m1", m1), ("m2", m2)]:
    print(label, repr(m), bool(m), m.pos, m.endpos, m.lastindex, m.lastgroup, m.re is p, m.string, m.regs)
    print(label, "grp", m.group(), m.group(0), m.group(1), m.group(2), m.group(3), m.group("w"), m.group("opt"), m.group(1, "n", 3, True, False))
    print(label, "idx", m[0], m[1], m["w"], m["n"], m["opt"])
    print(label, "grps", m.groups(), m.groups("DEF"), m.groupdict(), m.groupdict("DEF"))
    print(label, "span", m.start(), m.end(), m.span(), m.start("w"), m.end(2), m.span(3), m.span("opt"))

# Long match repr truncation (50 chars)
ml = mk("long_a").match("a" * 100)
print("long_match_repr", repr(ml))

# 2. Match.expand escapes & templates
for tmpl in ["plain", "\\0", "\\1", "\\2", "\\3", "\\g<0>", "\\g<01>", "\\g<w>", "\\g<opt>", "\\n\\r\\t\\a\\b\\f\\v\\\\", "\\077", "\\101", "\\."]:
    print("expand", repr(tmpl), repr(m1.expand(tmpl)))

# 3. sub and subn (templates, callables, count)
print("sub_tmpl", p.sub("[\\g<n>:\\g<w>:\\3]", "foo-42 and bar-9-x"))
print("subn_cnt1", p.subn("[\\1=\\2]", "foo-42 and bar-9-x", 1))
print("subn_cnt_neg", p.subn("Z", "foo-42 and bar-9-x", -1))
print("subn_nomatch", p.subn("Z", "nothing here"))

calls = []
def repl_cb(m):
    calls.append(m.span())
    return m.group("w").upper() + ":" + m.group("n")

print("subn_cb", p.subn(repl_cb, "foo-42 bar-9-x baz-1"), calls)
print("sub_cb_cnt", p.sub(lambda m: "(" + m[0] + ")", "a-1 b-2 c-3", 2))

# 4. Keyword argument binding on bound methods
f_search = p.search
f_match = p.match
f_pmatch = p.prefixmatch
f_fmatch = p.fullmatch
f_findall = p.findall
f_finditer = p.finditer
f_split = p.split
f_sub = p.sub
f_subn = p.subn
print("kw_search", f_search(string="xx foo-42 yy", pos=2, endpos=11).span())
mkw = f_match(string="xx foo-42", pos=3)
f_gd = mkw.groupdict
f_gs = mkw.groups
f_ex = mkw.expand
print("kw_match", f_gd(default="N"), f_gs(default="-"), f_ex(template="<\\g<w>>"))
print("kw_pmatch", f_pmatch(string="xx foo-42", pos=3).span())
print("kw_fmatch", f_fmatch(string="xx foo-42 yy", pos=3, endpos=9).span())
print("kw_findall", f_findall(string="a-1 b-2-x c-3", pos=0, endpos=10))
print("kw_finditer", [x.span() for x in f_finditer(string="a-1 b-2-x c-3", pos=3)])
print("kw_split", f_split(string="[a-1][b-2][c-3]", maxsplit=1))
print("kw_sub", f_sub(repl="\\2-\\1", string="a-1 b-2", count=1))
print("kw_subn", f_subn(repl="X", string="a-1 b-2", count=0))

# 5. Scanner
pt = mk("tok")
sc = pt.scanner("foo 123 bar_2", 0, 13)
print("sc_pat", sc.pattern is pt)
toks = []
while True:
    mt = sc.match()
    if mt is None:
        break
    toks.append((mt.lastgroup, mt.group(), mt.span(), mt.pos, mt.endpos))
print("sc_match", toks)

sc2 = mk("astar").scanner("aba")
print("sc_zw", [None if x is None else x.span() for x in [sc2.match(), sc2.match(), sc2.match(), sc2.match()]])

sc3 = mk("lit_a").scanner("xayaz", 0, 5)
print("sc_search", [None if x is None else (x.span(), x.pos, x.endpos) for x in [sc3.search(), sc3.search(), sc3.search()]])

# 6. Error handling
for bad in [99, -1, "missing", b"w", None]:
    try:
        m1.group(bad)
    except IndexError as e:
        print("bad_grp", repr(bad), type(e).__name__, e)
try:
    m1.expand("\\g<nope>")
except IndexError as e:
    print("bad_expand_name", type(e).__name__, e)
try:
    mk("lit_a").sub(lambda m: 123, "a")
except TypeError as e:
    print("bad_cb_ret", type(e).__name__, e)
