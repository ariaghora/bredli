# Native _sre core: Unicode UTF-8 strings, Unicode vs ASCII categories & IGNORECASE, BIGCHARSET, RANGE_UNI_IGNORE,
# non-BMP Deseret, bytes/bytearray/memoryview, and str/bytes type-mismatch errors.
import _sre

SPECS = {
    "word_ascii": ("\\w+", 256, [14, 4, 0, 1, 4294967295, 24, 9, 1, 4294967295, 13, 4, 8, 4, 0, 1, 1], 0, {}, (None,)),
    "word_uni": ("\\w+", 32, [14, 4, 0, 1, 4294967295, 24, 9, 1, 4294967295, 13, 4, 8, 14, 0, 1, 1], 0, {}, (None,)),
    "nword_uni": ("\\W+", 32, [14, 4, 0, 1, 4294967295, 24, 9, 1, 4294967295, 13, 4, 8, 15, 0, 1, 1], 0, {}, (None,)),
    "digit_ascii": ("\\d+", 256, [14, 4, 0, 1, 4294967295, 24, 9, 1, 4294967295, 13, 4, 8, 0, 0, 1, 1], 0, {}, (None,)),
    "digit_uni": ("\\d+", 32, [14, 4, 0, 1, 4294967295, 24, 9, 1, 4294967295, 13, 4, 8, 10, 0, 1, 1], 0, {}, (None,)),
    "space_ascii": ("\\s+", 256, [14, 4, 0, 1, 4294967295, 24, 9, 1, 4294967295, 13, 4, 8, 2, 0, 1, 1], 0, {}, (None,)),
    "space_uni": ("\\s+", 32, [14, 4, 0, 1, 4294967295, 24, 9, 1, 4294967295, 13, 4, 8, 12, 0, 1, 1], 0, {}, (None,)),
    "wb_uni": ("\\b\\w+\\b", 32, [14, 4, 0, 1, 4294967295, 6, 10, 24, 9, 1, 4294967295, 13, 4, 8, 14, 0, 1, 6, 10, 1], 0, {}, (None,)),
    "wb_ascii": ("\\b\\w+\\b", 256, [14, 4, 0, 1, 4294967295, 6, 3, 24, 9, 1, 4294967295, 13, 4, 8, 4, 0, 1, 6, 3, 1], 0, {}, (None,)),
    "uni_i_k": ("k", 34, [14, 4, 0, 1, 1, 40, 107, 1], 0, {}, (None,)),
    "uni_i_kelvin": ("\\u212a", 34, [14, 4, 0, 1, 1, 40, 107, 1], 0, {}, (None,)),
    "uni_i_s": ("s", 34, [14, 4, 0, 1, 1, 39, 6, 16, 115, 16, 383, 0, 1], 0, {}, (None,)),
    "uni_i_range": ("[j-l]", 34, [14, 4, 0, 1, 1, 39, 5, 22, 106, 108, 0, 1], 0, {}, (None,)),
    "uni_i_neg": ("[^a-z]", 34, [14, 4, 0, 1, 1, 39, 93, 21, 10, 3, 33685760, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 0, 0, 0, 134217726, 0, 0, 0, 0, 0, 131072, 0, 2147483648, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1], 0, {}, (None,)),
    "deseret_range": ("[\\U00010400-\\U00010427]+", 34, [14, 4, 0, 1, 4294967295, 24, 10, 1, 4294967295, 39, 5, 42, 66560, 66599, 0, 1, 1], 0, {}, (None,)),
    "deseret_lit": ("\\U00010400", 34, [14, 4, 0, 1, 1, 40, 66600, 1], 0, {}, (None,)),
    "big_cset": ("[a-z\\u0391-\\u03a9\\u0410-\\u042f]+", 34, [14, 4, 0, 1, 4294967295, 24, 129, 1, 4294967295, 39, 124, 10, 7, 50462976, 33686020, 33686018, 33686018, 33686018, 33686018, 33686018, 100794885, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 33686018, 0, 0, 0, 134217726, 0, 2097152, 0, 0, 0, 131072, 0, 2147483648, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 32, 0, 0, 4294836228, 6489087, 2293760, 0, 4294901760, 65535, 0, 0, 0, 0, 0, 0, 0, 0, 0, 127, 0, 0, 0, 0, 0, 0, 0, 0, 1073741824, 0, 0, 0, 1, 1], 0, {}, (None,)),
    "not_lit_u": ("[^a]+", 34, [14, 4, 0, 1, 4294967295, 24, 6, 1, 4294967295, 41, 97, 1, 1], 0, {}, (None,)),
    "not_lit_a": ("[^a]+", 258, [14, 4, 0, 1, 4294967295, 24, 6, 1, 4294967295, 33, 97, 1, 1], 0, {}, (None,)),
    "bytes_named": (b"(?P<w>\\w+)-(?P<n>\\d+)", 0, [14, 4, 0, 3, 4294967295, 17, 0, 24, 9, 1, 4294967295, 13, 4, 8, 4, 0, 1, 17, 1, 16, 45, 17, 2, 24, 9, 1, 4294967295, 13, 4, 8, 0, 0, 1, 17, 3, 1], 2, {"w": 1, "n": 2}, (None, "w", "n")),
    "bytes_i": (b"foo", 2, [14, 4, 0, 3, 3, 32, 102, 32, 111, 32, 111, 1], 0, {}, (None,)),
    "bytes_notlit": (b"[^a]+", 2, [14, 4, 0, 1, 4294967295, 24, 6, 1, 4294967295, 33, 97, 1, 1], 0, {}, (None,)),
    "uni_named": ("(?P<w>\\w+)-(?P<n>\\d+)", 32, [14, 4, 0, 3, 4294967295, 17, 0, 24, 9, 1, 4294967295, 13, 4, 8, 14, 0, 1, 17, 1, 16, 45, 17, 2, 24, 9, 1, 4294967295, 13, 4, 8, 10, 0, 1, 17, 3, 1], 2, {"w": 1, "n": 2}, (None, "w", "n")),
}

def mk(name):
    pat, fl, code, groups, gi, ig = SPECS[name]
    return _sre.compile(pat, fl, code, groups, gi, ig)

# 1. Unicode vs ASCII categories
text = "abc café 123 \u0664\u0665\u0666 \u041f\u0440\u0438\u0432\u0435\u0442 \U0001f600!"
print("w_ascii", mk("word_ascii").findall(text))
print("w_uni", mk("word_uni").findall(text))
print("nw_uni", mk("nword_uni").findall(text))
print("d_ascii", mk("digit_ascii").findall(text))
print("d_uni", mk("digit_uni").findall(text))
print("s_ascii", mk("space_ascii").split("a b\u00a0c\u2003d\u3000e"))
print("s_uni", mk("space_uni").split("a b\u00a0c\u2003d\u3000e"))
print("wb_uni", mk("wb_uni").findall("café! \u043c\u0438\u0440."))
print("wb_ascii", mk("wb_ascii").findall("café! world."))

# 2. Unicode IGNORECASE edge cases, BIGCHARSET, RANGE_UNI_IGNORE, NOT_LITERAL_UNI_IGNORE
print("uni_i",
      bool(mk("uni_i_k").match("\u212a")),
      bool(mk("uni_i_kelvin").match("k")),
      bool(mk("uni_i_s").match("\u017f")),
      bool(mk("uni_i_range").match("\u212a")),
      bool(mk("uni_i_neg").match("\u212a")),
      bool(mk("uni_i_neg").match("5")))
print("deseret", mk("deseret_range").findall("x\U00010428\U00010400\U0001044fy"), bool(mk("deseret_lit").match("\U00010428")))
print("big_cset", mk("big_cset").findall("Hello \u03a9\u03bc\u03ad\u03b3\u03b1 \u043f\u0440\u0438\u0432\u0435\u0442 123"))
print("not_lit", mk("not_lit_u").findall("aAbBcC"), mk("not_lit_a").findall("aAbBcC"))

# 3. Non-ASCII UTF-8 code-point spans & slicing & sub
pu = mk("uni_named")
us = "\U0001f600 café-\u0664\u0662 \u043c\u0438\u0440-99!"
print("uni_spans", [(m.span(), m.group(0), m.group("w"), m.group("n"), m.regs) for m in pu.finditer(us)])
print("uni_sub", pu.sub("[\\g<n>=\\g<w>]", us))

# 4. CATEGORY_LINEBREAK vs CATEGORY_UNI_LINEBREAK
p_lb = _sre.compile("", 0, [13, 4, 8, 6, 0, 1], 0, {}, (None,))
p_ulb = _sre.compile("", 0, [13, 4, 8, 16, 0, 1], 0, {}, (None,))
print("lb", [bool(p_lb.match(c)) for c in ["\n", "\r", "\x85", "\u2028", "\u2029", "a"]])
print("ulb", [bool(p_ulb.match(c)) for c in ["\n", "\r", "\x85", "\u2028", "\u2029", "a"]])

# 5. bytes, bytearray, memoryview
pb = mk("bytes_named")
print("bytes_repr", repr(pb), repr(mk("bytes_i")))
for label, target in [("bytes", b"alpha-10 beta-20"), ("ba", bytearray(b"alpha-10 beta-20")), ("mv", memoryview(b"alpha-10 beta-20"))]:
    m = pb.search(target)
    print(label, m.span(), m.group(0, "w", "n"), m.expand(rb"[\g<n>:\g<w>]"), pb.findall(target), pb.split(target, 1), pb.subn(rb"\2=\1", target))
print("bytes_cb", pb.sub(lambda m: m.group("w").upper(), bytearray(b"hi-1 bye-2")))
print("bytes_i", mk("bytes_i").findall(b"FOO bar Foo"), mk("bytes_notlit").findall(b"aAbBcC"))

# 6. Type mismatch errors
for pat_obj, bad in [(pu, b"abc"), (pb, "abc"), (pu, 123), (pb, 123)]:
    try:
        pat_obj.search(bad)
    except TypeError as e:
        print("mismatch", type(e).__name__, e)
