# Differential test for native `binascii` (CPython 3.15.3 Modules/binascii.c).
import binascii
from typing import Any, Callable


def check(label: str, fn: Callable[[], Any]) -> None:
    try:
        r = fn()
        print("OK", label, repr(r))
    except Exception as e:
        print("ERR", label, type(e).__name__, str(e))


# 1. Alphabet constants & doc
print("doc:", repr(binascii.__doc__))
for cname in [
    "ASCII85_ALPHABET",
    "BASE32HEX_ALPHABET",
    "BASE32_ALPHABET",
    "BASE64_ALPHABET",
    "BASE85_ALPHABET",
    "BINHEX_ALPHABET",
    "CRYPT_ALPHABET",
    "URLSAFE_BASE64_ALPHABET",
    "UU_ALPHABET",
    "Z85_ALPHABET",
]:
    val = getattr(binascii, cname)
    print("const", cname, len(val), repr(val))

# 2. Exception hierarchy
print("Error sub ValueError:", issubclass(binascii.Error, ValueError))
print("Error sub Exception:", issubclass(binascii.Error, Exception))
print("Error mod:", binascii.Error.__module__)
print("Incomplete sub Exception:", issubclass(binascii.Incomplete, Exception))
print("Incomplete sub ValueError:", issubclass(binascii.Incomplete, ValueError))
print("Incomplete mod:", binascii.Incomplete.__module__)

try:
    raise binascii.Error("boom")
except ValueError as e:
    print("caught Error as ValueError:", type(e).__name__, str(e))

try:
    raise binascii.Incomplete("partial")
except binascii.Incomplete as e:
    print("caught Incomplete:", type(e).__name__, str(e))

# 3. Base64 (b2a_base64 / a2b_base64)
for payload in [b"", b"f", b"fo", b"foo", b"foob", b"fooba", b"foobar", bytes(range(256))]:
    enc = binascii.b2a_base64(payload)
    enc_nonl = binascii.b2a_base64(payload, newline=False)
    enc_nopad = binascii.b2a_base64(payload, padded=False, newline=False)
    dec1 = binascii.a2b_base64(enc)
    dec2 = binascii.a2b_base64(enc_nonl, strict_mode=True)
    dec3 = binascii.a2b_base64(enc_nopad, padded=False)
    print("b64 rt:", len(payload), dec1 == payload, dec2 == payload, dec3 == payload, repr(enc_nonl[:20]))

print("b64 ba/mv:", binascii.b2a_base64(bytearray(b"abc"), newline=False),
      binascii.b2a_base64(memoryview(b"abc"), newline=False))
print("a2b_b64 types:", binascii.a2b_base64("YWJj"),
      binascii.a2b_base64(bytearray(b"YWJj")),
      binascii.a2b_base64(memoryview(b"YWJj")))
print("b64 wrap:", [binascii.b2a_base64(b"0123456789ab", wrapcol=w, newline=False) for w in [0, 1, 3, 4, 5, 8, 10]])
print("b64 wrap nl:", binascii.b2a_base64(b"abcdef", wrapcol=4, newline=True),
      binascii.b2a_base64(b"", wrapcol=4, newline=True))
print("b64 urlsafe:", binascii.b2a_base64(b"\xfb\xff\xfe", newline=False, alphabet=binascii.URLSAFE_BASE64_ALPHABET))
print("b64 urlsafe dec:", binascii.a2b_base64(b"-__-", strict_mode=True, alphabet=binascii.URLSAFE_BASE64_ALPHABET))

check("b64 wrapcol -1", lambda: binascii.b2a_base64(b"a", wrapcol=-1))
check("b64 bad alpha len", lambda: binascii.b2a_base64(b"a", alphabet=b"abc"))
check("b64 str err", lambda: binascii.b2a_base64("abc"))
check("a2b_b64 non-ascii", lambda: binascii.a2b_base64("\u00e9"))
check("a2b_b64 int", lambda: binascii.a2b_base64(123))
check("a2b_b64 strict leading =", lambda: binascii.a2b_base64(b"=AAA", strict_mode=True))
check("a2b_b64 strict bad char", lambda: binascii.a2b_base64(b"AA!A", strict_mode=True))
check("a2b_b64 strict excess pad", lambda: binascii.a2b_base64(b"Zg===", strict_mode=True))
check("a2b_b64 strict excess pad2", lambda: binascii.a2b_base64(b"AAAA=", strict_mode=True))
check("a2b_b64 strict excess data", lambda: binascii.a2b_base64(b"Zg==Zg==", strict_mode=True))
check("a2b_b64 strict padded=F pad", lambda: binascii.a2b_base64(b"Zg==", strict_mode=True, padded=False))
check("a2b_b64 ignorechars ok", lambda: binascii.a2b_base64(b"Zg= =\n", ignorechars=b" \n"))
check("a2b_b64 ignorechars default strict", lambda: binascii.a2b_base64(b"Zg!==", ignorechars=b" "))
check("a2b_b64 ignorechars strict=F", lambda: binascii.a2b_base64(b"Zg!==", strict_mode=False, ignorechars=b" "))
check("a2b_b64 len 1", lambda: binascii.a2b_base64(b"A"))
check("a2b_b64 bad pad", lambda: binascii.a2b_base64(b"Zg="))
check("a2b_b64 no pad padded=T", lambda: binascii.a2b_base64(b"Zg"))
check("a2b_b64 no pad padded=F", lambda: binascii.a2b_base64(b"Zg", padded=False))
check("a2b_b64 canonical bad", lambda: binascii.a2b_base64(b"Zh==", canonical=True))
check("a2b_b64 canonical false", lambda: binascii.a2b_base64(b"Zh==", canonical=False))
check("a2b_b64 nonstrict trailing", lambda: binascii.a2b_base64(b"Zg==!@#"))
check("a2b_b64 nonstrict pad data", lambda: binascii.a2b_base64(b"Zg==Zg=="))
check("a2b_b64 nonstrict Zg=x=", lambda: binascii.a2b_base64(b"Zg=x="))
check("a2b_b64 nonstrict ===", lambda: binascii.a2b_base64(b"==="))
check("a2b_b64 nonstrict Z=g=", lambda: binascii.a2b_base64(b"Z=g="))

# 4. Base32 (b2a_base32 / a2b_base32)
for payload in [b"", b"f", b"fo", b"foo", b"foob", b"fooba", b"foobar", bytes(range(64))]:
    e1 = binascii.b2a_base32(payload)
    e2 = binascii.b2a_base32(payload, padded=False)
    e3 = binascii.b2a_base32(payload, alphabet=binascii.BASE32HEX_ALPHABET)
    print("b32 rt:", len(payload),
          binascii.a2b_base32(e1) == payload,
          binascii.a2b_base32(e2, padded=False) == payload,
          binascii.a2b_base32(e3, alphabet=binascii.BASE32HEX_ALPHABET) == payload,
          repr(e1[:16]))

print("b32 wrap:", [binascii.b2a_base32(b"0123456789", wrapcol=w) for w in [0, 4, 8, 12]])
check("b32 wrapcol -1", lambda: binascii.b2a_base32(b"a", wrapcol=-1))
check("b32 bad alpha", lambda: binascii.b2a_base32(b"a", alphabet=b"A" * 31))
check("a2b_b32 bad char", lambda: binascii.a2b_base32(b"MY!====="))
check("a2b_b32 len 1", lambda: binascii.a2b_base32(b"M", padded=False))
check("a2b_b32 len 3", lambda: binascii.a2b_base32(b"MYA", padded=False))
check("a2b_b32 len 6", lambda: binascii.a2b_base32(b"MYAAAA", padded=False))
check("a2b_b32 missing pad", lambda: binascii.a2b_base32(b"MY"))
check("a2b_b32 pad when unpadded", lambda: binascii.a2b_base32(b"MY==", padded=False))
check("a2b_b32 excess pad", lambda: binascii.a2b_base32(b"MY======="))
check("a2b_b32 leading pad", lambda: binascii.a2b_base32(b"=AAAAAAA"))
check("a2b_b32 pad then data", lambda: binascii.a2b_base32(b"MY======MY======"))
check("a2b_b32 canonical bad", lambda: binascii.a2b_base32(b"MZ======", canonical=True))
check("a2b_b32 ignorechars", lambda: binascii.a2b_base32(b"M Y = = = = = =", ignorechars=b" "))

# 5. Base85 & Ascii85
for payload in [b"", b"a", b"ab", b"abc", b"abcd", b"\x00\x00\x00\x00", b"    ", b"\xff\xff\xff\xff", bytes(range(37))]:
    b85 = binascii.b2a_base85(payload)
    b85p = binascii.b2a_base85(payload, pad=True)
    z85 = binascii.b2a_base85(payload, alphabet=binascii.Z85_ALPHABET)
    a85 = binascii.b2a_ascii85(payload)
    a85f = binascii.b2a_ascii85(payload, foldspaces=True, adobe=True)
    print("b85/a85 rt:", len(payload),
          binascii.a2b_base85(b85) == payload,
          binascii.a2b_base85(z85, alphabet=binascii.Z85_ALPHABET) == payload,
          binascii.a2b_ascii85(a85) == payload,
          binascii.a2b_ascii85(a85f, foldspaces=True, adobe=True) == payload,
          repr(b85p[:12]))

print("b85 wrap:", [binascii.b2a_base85(b"0123456789ab", wrapcol=w) for w in [0, 3, 5, 12]])
print("a85 adobe wrap:", [binascii.b2a_ascii85(b"abcd", wrapcol=w, adobe=True) for w in range(1, 10)])
print("a85 pad zero:", binascii.b2a_ascii85(b"\x00", pad=True), binascii.b2a_ascii85(b"\x00", pad=False))

check("a2b_b85 len 1", lambda: binascii.a2b_base85(b"0"))
check("a2b_b85 overflow", lambda: binascii.a2b_base85(b"00000~~~~~"))
check("a2b_b85 bad char", lambda: binascii.a2b_base85(b"  00,00", ignorechars=b" "))
check("a2b_b85 canonical", lambda: binascii.a2b_base85(b"01", canonical=True))
check("a2b_a85 len 1", lambda: binascii.a2b_ascii85(b"!"))
check("a2b_a85 z inside", lambda: binascii.a2b_ascii85(b"az"))
check("a2b_a85 y inside", lambda: binascii.a2b_ascii85(b"ay", foldspaces=True))
check("a2b_a85 y nofold", lambda: binascii.a2b_ascii85(b"y"))
check("a2b_a85 adobe no end", lambda: binascii.a2b_ascii85(b"z", adobe=True))
check("a2b_a85 adobe ok no start", lambda: binascii.a2b_ascii85(b"z~>", adobe=True))
check("a2b_a85 overflow", lambda: binascii.a2b_ascii85(b's8W-"'))
check("a2b_a85 canonical 5!", lambda: binascii.a2b_ascii85(b"!!!!!", canonical=True))
check("a2b_a85 canonical partial bad", lambda: binascii.a2b_ascii85(b"@0", canonical=True))
check("a2b_a85 canonical partial ok", lambda: binascii.a2b_ascii85(b"@/", canonical=True))

# 6. Hex (hexlify / b2a_hex / unhexlify / a2b_hex)
print("hex basic:", binascii.hexlify(b"\x01\xab\xff"), binascii.b2a_hex(bytearray(b"\x01\xab\xff")))
print("hex sep:", binascii.hexlify(b"\x01\xab\xff", ":"),
      binascii.b2a_hex(b"\x01\xab\xff", b"-", 2),
      binascii.b2a_hex(b"\x01\xab\xff", b"-", -2),
      binascii.b2a_hex(b"\x01\xab\xff", sep=":", bytes_per_sep=0),
      binascii.b2a_hex(b"\x01\x02", "\x80"),
      binascii.b2a_hex(b"\x01\x02", b"\x80"))
print("unhex:", binascii.unhexlify(b"01abFF"), binascii.a2b_hex("01ABff"),
      binascii.unhexlify(b"01:ab:ff", ignorechars=b":"))
check("hex sep bad len", lambda: binascii.hexlify(b"\x01", "::"))
check("hex sep non-latin1", lambda: binascii.hexlify(b"\x01\x02", "\u0100"))
check("hex sep bad type int", lambda: binascii.hexlify(b"\x01", 58))
check("hex sep bad type ba", lambda: binascii.hexlify(b"\x01\x02", bytearray(b":")))
check("unhex odd", lambda: binascii.unhexlify(b"abc"))
check("unhex non-hex", lambda: binascii.unhexlify(b"abzz"))
check("unhex ignore odd", lambda: binascii.a2b_hex(b"01:a", ignorechars=b":"))

# 7. UU (b2a_uu / a2b_uu)
for payload in [b"", b"a", b"hello", b"\x00\x00\x00", bytes(range(45))]:
    u1 = binascii.b2a_uu(payload)
    u2 = binascii.b2a_uu(payload, backtick=True)
    print("uu rt:", len(payload), binascii.a2b_uu(u1) == payload, binascii.a2b_uu(u2) == payload, repr(u1[:16]))
check("uu 46 bytes", lambda: binascii.b2a_uu(b"x" * 46))
check("uu empty", lambda: binascii.a2b_uu(b""))
check("uu illegal", lambda: binascii.a2b_uu(b"#\x01\x01\x01\x01\n"))
check("uu garbage", lambda: binascii.a2b_uu(b"%:&5L;&\\`XXXX\n"))
check("uu pad space", lambda: binascii.a2b_uu(b"!00  \n"))
check("uu pad backtick", lambda: binascii.a2b_uu(b"!00``\n"))
check("uu truncated", lambda: binascii.a2b_uu(b"%:&5"))
check("uu str", lambda: binascii.a2b_uu(" \n"))

# 8. Quoted-Printable (b2a_qp / a2b_qp)
for args in [
    (b"hello world\n", False, True, False),
    (b"hello \nworld\t\r\nend ", False, True, False),
    (b"a b\tc", True, True, False),
    (b"a\nb\rc\r\n", False, False, False),
    (b"a b_c\t", False, True, True),
    (b"a b_c\t", True, True, True),
    (b"a" * 76, False, True, False),
    (b"a" * 77, False, True, False),
    (b"a" * 80, False, True, False),
    (b".\n.a\n..\n", False, True, False),
    (b"a=b\x00\x7f\x80\xff", False, True, False),
    (b"a \r\nb\t\r\n.\r\n", False, True, False),
    (b".", False, True, False),
    (b"a" * 75 + b".\n", False, True, False),
]:
    enc = binascii.b2a_qp(args[0], quotetabs=args[1], istext=args[2], header=args[3])
    dec = binascii.a2b_qp(enc, header=args[3])
    print("qp:", repr(enc), "dec_ok:", dec == args[0] or (b"\r\n" in args[0] and args[2]))

for raw, hdr in [
    (b"hello=20world=\n!", False),
    (b"foo=\r\nbar", False),
    (b"a=\rx\ny", False),
    (b"=ZZ=2g=2", False),
    (b"=2a=ff", False),
    (b"a_b=20c", True),
    (b"a_b=20c", False),
    (b"abc=", False),
]:
    print("a2b_qp:", repr(binascii.a2b_qp(raw, header=hdr)))
print("a2b_qp str:", binascii.a2b_qp("hello=20world"))

# 9. CRC32 & CRC_HQX
all_bytes = bytes(range(256))
print("crc32 empty:", binascii.crc32(b""))
print("crc32 hello:", binascii.crc32(b"hello world"))
print("crc32 incr:", binascii.crc32(b" world", binascii.crc32(b"hello")))
print("crc32 all:", binascii.crc32(all_bytes), binascii.crc32(bytearray(all_bytes)), binascii.crc32(memoryview(all_bytes)))
print("crc32 neg/big:", binascii.crc32(b"a", -1), binascii.crc32(b"a", 1 << 40))
print("crc_hqx empty:", binascii.crc_hqx(b"", 0))
print("crc_hqx hello:", binascii.crc_hqx(b"hello world", 0))
print("crc_hqx incr:", binascii.crc_hqx(b" world", binascii.crc_hqx(b"hello", 0)))
print("crc_hqx all:", binascii.crc_hqx(all_bytes, 0), binascii.crc_hqx(b"a", 0x12345678))
check("crc32 str err", lambda: binascii.crc32("abc"))
check("crc_hqx str err", lambda: binascii.crc_hqx("abc", 0))

# 10. Star import check
from binascii import *
print("star import:", b2a_base64(b"ok", newline=False), a2b_hex(b"6f6b"), crc32(b"ok"), len(BASE64_ALPHABET), issubclass(Error, ValueError), issubclass(Incomplete, Exception))
