# \N{...} named Unicode escapes in string literals and f-strings.
print("dagger:", repr("\N{DAGGER}"))
print("phi:", repr("\N{GREEK SMALL LETTER PHI}"))
print("lower:", repr("\N{greek small letter final sigma}"))
print("bullet:", repr("\N{BULLET}"))
print("cafe:", repr("caf\N{LATIN SMALL LETTER E WITH ACUTE}"))
print("alias:", repr("\N{LF}"), repr("\N{BEL}"), repr("\N{ZWSP}"))
print("hangul:", repr("\N{HANGUL SYLLABLE GA}"), repr("\N{HANGUL SYLLABLE HIH}"))
print("cjk:", repr("\N{CJK UNIFIED IDEOGRAPH-4E00}"), repr("\N{CJK UNIFIED IDEOGRAPH-9FFF}"))
print("raw:", repr(r"\N{DAGGER}"))
x = 42
print("fstr:", repr(f"\N{DAGGER}{x}"))
print("fspec:", repr(f"{x:\N{BULLET}>5}"))
print("triple:", repr("""\N{DAGGER}\N{BULLET}"""))
