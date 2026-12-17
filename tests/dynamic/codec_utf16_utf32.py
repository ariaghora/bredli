# the utf-16 and utf-32 codecs (plain, -le, -be): encode, decode, byte order marks and the error handlers
def tryenc(label: str, s: str, name: str, eh: str) -> None:
    try:
        print(label, s.encode(name, eh).hex())
    except Exception as e:
        print(label, type(e).__name__, e)


def trydec(label: str, data: bytes, name: str, eh: str) -> None:
    try:
        print(label, repr(data.decode(name, eh)))
    except Exception as e:
        print(label, type(e).__name__, e)


text = "héllo € \U0001d11e"
for name in ["utf-16", "utf-16-le", "utf-16-be", "utf-32", "utf-32-le", "utf-32-be", "UTF16", "u32", "utf_16le", "UTF-32BE"]:
    b = text.encode(name)
    print(name, b.hex(), b.decode(name) == text, len(b))
print("".encode("utf-16"), "".encode("utf-16-le"), "".encode("utf-32"))
print(bytes("ab", "utf-16-be"), str(b"a\x00b\x00", "utf-16-le"))

print(b"\xff\xfea\x00".decode("utf-16"), b"\xfe\xff\x00a".decode("utf-16"), b"a\x00".decode("utf-16"))
print(repr(b"\xff\xfea\x00".decode("utf-16-le")), repr(b"\xfe\xff\x00a".decode("utf-16-be")))
print(repr(b"\xff\xfe\x00\x00a\x00\x00\x00".decode("utf-32")), repr(b"\x00\x00\xfe\xff\x00\x00\x00a".decode("utf-32")))

sur = "a" + chr(0xD800) + "b" + chr(0xDC80)
for eh in ["strict", "ignore", "replace", "backslashreplace", "xmlcharrefreplace", "surrogateescape", "nosuch"]:
    tryenc("enc utf-16 " + eh, sur, "utf-16", eh)
    tryenc("enc utf-32-be " + eh, sur, "utf-32-be", eh)
tryenc("enc run", chr(0xD800) + chr(0xD801) + "x", "utf-16-le", "strict")
print("x".encode(encoding="utf-16-le", errors="strict"))

bad = [
    b"a",
    b"a\x00b",
    b"\x00\xd8",
    b"\x00\xd8a",
    b"\x00\xd8a\x00",
    b"\x00\xdca\x00",
    b"\x00\xd8\x00\xd8",
    b"a\x00\x00\xd8",
    b"a\x00\x00\xdc\x00\xdc",
]
for i, data in enumerate(bad):
    for eh in ["strict", "ignore", "replace", "backslashreplace", "surrogateescape", "xmlcharrefreplace"]:
        trydec("dec16 %d %s" % (i, eh), data, "utf-16-le", eh)
bad32 = [b"a", b"a\x00\x00", b"a\x00\x00\x00b", b"\x00\x00\x11\x00", b"\x00\xd8\x00\x00", b"\x00\xd8\x00\x00a\x00\x00\x00", b"\x00\x00\x11\x00\xff\xff\xff\xff"]
for i, data in enumerate(bad32):
    for eh in ["strict", "ignore", "replace", "backslashreplace", "surrogateescape"]:
        trydec("dec32 %d %s" % (i, eh), data, "utf-32-le", eh)
trydec("dec16 plain odd", b"\xff\xfe\x61", "utf-16", "strict")
trydec("dec32 plain odd", b"\xff\xfe\x00\x00\x61", "utf-32", "strict")
trydec("dec bomonly", b"\xff\xfe", "utf-16", "strict")
trydec("dec16 plain 1", b"a", "utf-16", "strict")
trydec("dec32 plain 3", b"a\x00\x00", "utf-32", "strict")
trydec("dec16 plain be", b"\xfe\xff\xd8\x00", "utf-16", "strict")
trydec("dec unknown handler", b"a", "utf-16", "nosuch")
trydec("dec bom stays", b"\xff\xfe", "utf-16-le", "strict")
