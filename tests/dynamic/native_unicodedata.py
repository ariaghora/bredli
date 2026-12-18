import unicodedata
from unicodedata import (
    UCD,
    bidirectional,
    category,
    combining,
    decimal,
    decomposition,
    digit,
    east_asian_width,
    is_normalized,
    lookup,
    mirrored,
    name,
    normalize,
    numeric,
    ucd_3_2_0,
    unidata_version,
)


def err_of(fn, *args):
    try:
        return ("OK", fn(*args))
    except Exception as e:
        return (type(e).__name__, str(e))


print("versions:", unidata_version, ucd_3_2_0.unidata_version)
print("ucd-type:", isinstance(ucd_3_2_0, UCD), type(ucd_3_2_0) is UCD)
print("ucd-ctor:", err_of(UCD))

# 1. Core property queries across ASCII, Latin, Greek, Arabic, Devanagari, CJK, Hangul, Emoji, Surrogates, Nonchars, PUA
sample_chars = [
    "\x00", "\t", " ", "0", "9", "A", "z", "(", ")", "[",
    "\u00a0", "\u00b2", "\u00bd", "\u00df", "\u00e9", "\u0300", "\u0301", "\u031b", "\u03a3",
    "\u05d0", "\u0665", "\u06f9", "\u096b", "\u09e8",
    "\u1100", "\u1161", "\u11a8",
    "\u200b", "\u202e", "\u2070", "\u212b", "\u2154", "\u216b", "\u2460", "\u2780",
    "\u3000", "\u3042", "\u3400", "\u4e00", "\u9fff",
    "\uac00", "\ud7a3", chr(0xD800), "\ue000",
    "\uf900", "\ufb01", "\ufe00", "\uff21", "\uffff",
    "\U00010107", "\U00013460", "\U00017000", "\U00018b00", "\U0001b170",
    "\U0001d15e", "\U0001d7ce", "\U0001f514", "\U0001f600",
    "\U00020000", "\U0002f868", "\U00030000", "\U0003fffe",
    "\U000e0001", "\U000e0100", "\U000f0000", "\U0010ffff",
]

for ch in sample_chars:
    cp = ord(ch)
    print(
        f"U+{cp:04X}",
        category(ch),
        bidirectional(ch),
        combining(ch),
        east_asian_width(ch),
        mirrored(ch),
        type(mirrored(ch)).__name__,
        decimal(ch, -1),
        digit(ch, -1),
        numeric(ch, None),
        decomposition(ch),
        name(ch, "<NONE>"),
    )

# Return types for decimal / digit / numeric / combining / mirrored / is_normalized
print(
    "ret-types:",
    type(decimal("5")).__name__,
    type(digit("\u00b2")).__name__,
    type(numeric("5")).__name__,
    type(numeric("\u00bd")).__name__,
    type(combining("\u0301")).__name__,
    type(mirrored("(")).__name__,
    type(is_normalized("NFC", "abc")).__name__,
)

# 2. lookup(): official names, case-insensitivity, bytes, memoryview, Hangul, hex algorithmic ranges, NameAliases, NamedSequences
lookup_names = [
    "LATIN SMALL LETTER A",
    "latin small letter a",
    "GREEK CAPITAL LETTER ALPHA",
    "VULGAR FRACTION ONE HALF",
    "BELL",
    "PILE OF POO",
    "HANGUL SYLLABLE GA",
    "hangul syllable ga",
    "HANGUL SYLLABLE A",
    "HANGUL SYLLABLE HIH",
    "HANGUL SYLLABLE GWAELH",
    "CJK UNIFIED IDEOGRAPH-3400",
    "cjk unified ideograph-4e00",
    "CJK UNIFIED IDEOGRAPH-20000",
    "CJK UNIFIED IDEOGRAPH-30000",
    "CJK COMPATIBILITY IDEOGRAPH-F900",
    "CJK COMPATIBILITY IDEOGRAPH-2F800",
    "TANGUT IDEOGRAPH-17000",
    "KHITAN SMALL SCRIPT CHARACTER-18B00",
    "NUSHU CHARACTER-1B170",
    "EGYPTIAN HIEROGLYPH-13460",
    # NameAliases (control, abbreviation, correction, figment, alternate)
    "NULL",
    "null",
    "BEL",
    "LF",
    "NUL",
    "PRESENTATION FORM FOR VERTICAL RIGHT WHITE LENTICULAR BRAKCET",
    "PRESENTATION FORM FOR VERTICAL RIGHT WHITE LENTICULAR BRACKET",
    "WEIERSTRASS ELLIPTIC FUNCTION",
    "BYTE ORDER MARK",
    # NamedSequences (multi-codepoint)
    "KEYCAP NUMBER SIGN",
    "keycap number sign",
    "LATIN CAPITAL LETTER A WITH MACRON AND GRAVE",
    "MODIFIER LETTER EXTRA-HIGH EXTRA-LOW CONTOUR TONE BAR",
]
for nm in lookup_names:
    res = lookup(nm)
    print("lookup:", nm, [hex(ord(c)) for c in res])

print("lookup-bytes:", repr(lookup(b"LATIN SMALL LETTER A")))
print("lookup-mv:", err_of(lookup, memoryview(b"GREEK SMALL LETTER PI")))

# Round-trip name(lookup(n)) on algorithmic & non-algorithmic characters
rt_cps = [0x0041, 0x00E9, 0x03B1, 0x3400, 0x4E00, 0x9FFF, 0xAC00, 0xAC01, 0xC544, 0xD7A3, 0xF900, 0x13460, 0x17000, 0x18B00, 0x1B170, 0x1F514, 0x20000, 0x2F800]
rt_ok = True
for cp in rt_cps:
    nm = name(chr(cp))
    if lookup(nm) != chr(cp):
        rt_ok = False
        print("RT-FAIL:", hex(cp), nm)
print("round-trip-ok:", rt_ok)

# 3. Normalization: NFC, NFD, NFKC, NFKD, is_normalized
norm_strings = [
    "",
    "hello world 123",
    "e\u0301",
    "\u00e9",
    "a\u0300\u0315\u0301",
    "o\u031b\u0300",
    "o\u0300\u031b",
    "a\u0323\u0302",
    "a\u0302\u0323",
    "\u1e0b\u0323",
    "\u1e0d\u0307",
    "\u00c5",
    "\u212b",
    "A\u030a",
    "\ufb01\ufb03\u2126\u212a",
    "\u00bd \u00b2 \u2460 \uff21\uff22\uff23",
    "\u03d3",
    "\u03d4",
    # Hangul algorithmic decomposition and composition
    "\uac00",
    "\uac01",
    "\ud7a3",
    "\u1100\u1161",
    "\u1100\u1161\u11a8",
    "\u1112\u1175\u11c2",
    "\uac00\u11a8",
    "\u1100\u0300\u1161",
    "\uac00\u0300\u11a8",
    "\u1100\u1161\u0300\u11a8",
    # Combining starter blocking & multiple marks
    "\u0b47\u0300\u0b3e",
    "\u0b47\u0b3e",
    "\u0300\u0301a",
    "\u0061\u0301\u0300",
    "\u0061\u0300\u0301",
    # Composition exclusions (must NOT compose back in NFC!)
    "\u0958",  # DEVANAGARI LETTER QA -> 0915 093C (excluded)
    "\u0915\u093c",
    "\u0f43",  # TIBETAN LETTER GHA -> 0F42 0FB7 (excluded)
    "\u2adc",  # FORKING -> 2ADD 0338 (excluded)
    "\ufb1d",  # HEBREW LETTER YOD WITH HIRIQ -> 05D9 05B4 (excluded)
    # Musical symbols & supplementary decompositions
    "\U0001d15e",
    "\U0001d160",
    "\U0002f868",
    # Long combining chain (CCC reordering stress test)
    "a\u0301\u0315\u0300\u0316\u0323\u031b\u0308\u0302",
    # Lone surrogate pass-through
    "x" + chr(0xD800) + "y",
]

for s in norm_strings:
    row = []
    for form in ("NFC", "NFD", "NFKC", "NFKD"):
        ns = normalize(form, s)
        isn = is_normalized(form, s)
        isn2 = is_normalized(form, ns)
        row.append((form, [hex(ord(c)) for c in ns], isn, isn2))
    print("norm:", [hex(ord(c)) for c in s], row)

# 4. ucd_3_2_0 parity: version deltas, name/lookup differences, Corrigendum #4 normalization
u3_chars = ["A", "\u00e9", "\u0301", "\u1b06", "\U0001f514", "\U0001f600", "\U0002f868", "\U0002f874", "\U0002f91f", "\U0002f95f", "\U0002f9bf"]
for ch in u3_chars:
    print(
        f"u3 U+{ord(ch):04X}",
        ucd_3_2_0.category(ch),
        repr(ucd_3_2_0.bidirectional(ch)),
        ucd_3_2_0.combining(ch),
        ucd_3_2_0.east_asian_width(ch),
        ucd_3_2_0.mirrored(ch),
        ucd_3_2_0.decimal(ch, -1),
        ucd_3_2_0.digit(ch, -1),
        ucd_3_2_0.numeric(ch, None),
        repr(ucd_3_2_0.decomposition(ch)),
        ucd_3_2_0.name(ch, "<NONE>"),
        [hex(ord(c)) for c in ucd_3_2_0.normalize("NFD", ch)],
        [hex(ord(c)) for c in ucd_3_2_0.normalize("NFC", ch)],
        ucd_3_2_0.is_normalized("NFD", ch),
    )

print("u3-lookup-space:", repr(ucd_3_2_0.lookup("SPACE")))
print("u3-lookup-bell:", repr(ucd_3_2_0.lookup("BELL")))
print("u3-lookup-hangul:", repr(ucd_3_2_0.lookup("HANGUL SYLLABLE GA")))
print("u3-lookup-null:", err_of(ucd_3_2_0.lookup, "NULL"))
print("u3-lookup-seq:", err_of(ucd_3_2_0.lookup, "KEYCAP NUMBER SIGN"))
print("u3-nfc-1b05-1b35:", [hex(ord(c)) for c in ucd_3_2_0.normalize("NFC", "\u1b05\u1b35")])

# 5. Error types and exact messages
print("err-cat-0:", err_of(category))
print("err-cat-int:", err_of(category, 1))
print("err-cat-empty:", err_of(category, ""))
print("err-cat-2chr:", err_of(category, "ab"))
print("err-cat-2arg:", err_of(category, "a", "b"))
print("err-bidi-empty:", err_of(bidirectional, ""))
print("err-comb-2chr:", err_of(combining, "ab"))
print("err-eaw-empty:", err_of(east_asian_width, ""))
print("err-mir-empty:", err_of(mirrored, ""))
print("err-decmp-empty:", err_of(decomposition, ""))

print("err-name-0:", err_of(name))
print("err-name-int:", err_of(name, 1))
print("err-name-empty:", err_of(name, ""))
print("err-name-3arg:", err_of(name, "a", "b", "c"))
print("err-name-missing:", err_of(name, "\x00"))
print("err-name-def:", name("\x00", None), name("\x00", "fallback"))

print("err-dec-missing:", err_of(decimal, "a"))
print("err-dec-def:", decimal("a", -99))
print("err-dig-missing:", err_of(digit, "a"))
print("err-dig-def:", digit("a", None))
print("err-num-missing:", err_of(numeric, "a"))
print("err-num-def:", numeric("a", 0.0))

print("err-lkp-0:", err_of(lookup))
print("err-lkp-int:", err_of(lookup, 1))
print("err-lkp-ba:", err_of(lookup, bytearray(b"SPACE")))
print("err-lkp-nosuch:", err_of(lookup, "NO SUCH NAME"))
print("err-lkp-empty:", err_of(lookup, ""))
print("err-lkp-nonascii:", err_of(lookup, "\u00e9"))
print("err-lkp-nul:", err_of(lookup, "A\x00B"))
print("err-lkp-leading0:", err_of(lookup, "CJK UNIFIED IDEOGRAPH-04E00"))
print("err-lkp-badhangul:", err_of(lookup, "HANGUL SYLLABLE GAA"))
print("err-lkp-badcjk:", err_of(lookup, "CJK UNIFIED IDEOGRAPH-33FF"))

print("err-norm-0:", err_of(normalize))
print("err-norm-1:", err_of(normalize, "NFC"))
print("err-norm-formtype:", err_of(normalize, 1, "a"))
print("err-norm-strtype:", err_of(normalize, "NFC", 1))
print("err-norm-badform:", err_of(normalize, "BAD", "a"))
print("err-isnorm-badform:", err_of(is_normalized, "BAD", "a"))

print("err-u3-cat-0:", err_of(ucd_3_2_0.category))
print("err-u3-cat-empty:", err_of(ucd_3_2_0.category, ""))
print("err-u3-name-missing:", err_of(ucd_3_2_0.name, "\U0001f514"))

# Keyword argument rejection
try:
    unicodedata.category(chr="a")
except TypeError as e:
    print("err-kw:", type(e).__name__, str(e))
