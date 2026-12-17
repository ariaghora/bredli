# str.upper and str.lower: ASCII, Latin-1, Greek (final sigma), special cases (sharp s, ligatures), CJK unchanged
words: list[str] = ["hello", "Hello World", "ÄÖÜäöü", "straße", "ΑΣΣ", "ΟΔΥΣΣΕΥΣ", "ǅ", "ﬁne", "日本語", "", "123 abc!", "İstanbul"]
for w in words:
    print(w, w.upper(), w.lower(), len(w.upper()), len(w.lower()))
print("ß".upper(), "ﬃ".upper(), "ŉ".upper())
print("ΑΣ".lower(), "ΑΣ Β".lower(), "Σ".lower(), "ΑΣΑ".lower())
print("İ".lower(), len("İ".lower()))
print(("abc".upper() + "DEF".lower()).upper())
