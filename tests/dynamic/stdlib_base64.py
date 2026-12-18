# Differential test for unmodified CPython 3.15.3 `Lib/base64.py` on top of native `binascii`.
import base64
import binascii
import io
from typing import Any, Callable


def check(label: str, fn: Callable[[], Any]) -> None:
    try:
        r = fn()
        print("OK", label, repr(r))
    except Exception as e:
        print("ERR", label, type(e).__name__, str(e))


samples = [b"", b"a", b"ab", b"abc", b"abcd", b"abcde", b"hello world!", b"\x00\x00\x00\x00    \xff\xfe\xfd", bytes(range(256))]

# 1. b64encode / b64decode / standard_b64* / urlsafe_b64*
for s in samples:
    e = base64.b64encode(s)
    assert base64.b64decode(e) == s
    assert base64.b64decode(e.decode("ascii")) == s
    assert base64.b64decode(e, validate=True) == s
    eu = base64.b64encode(s, padded=False)
    assert base64.b64decode(eu, padded=False) == s
    es = base64.standard_b64encode(s)
    assert base64.standard_b64decode(es) == s
    u = base64.urlsafe_b64encode(s)
    assert base64.urlsafe_b64decode(u) == s
    unp = base64.urlsafe_b64encode(s, padded=False)
    assert base64.urlsafe_b64decode(unp, padded=False) == s
    alt = base64.b64encode(s, altchars=b"-_")
    assert alt == u
    assert base64.b64decode(alt, altchars=b"-_", validate=True) == s
print("b64 all roundtrips ok:", len(samples))

print("b64 wrapcol:", base64.b64encode(b"0123456789abcdef", wrapcol=8))
print("b64 ignorechars:", base64.b64decode(b"aGVs\nbG8=\n", ignorechars=b"\n"))
print("b64 mv/ba:", base64.b64encode(bytearray(b"xyz")), base64.b64encode(memoryview(b"xyz")))
check("b64 non-ascii", lambda: base64.b64decode("\u00e9"))
check("b64 bad altchars", lambda: base64.b64encode(b"a", altchars=b"x"))
check("b64 validate bad", lambda: base64.b64decode(b"aGVs!G8=", validate=True))
check("b64 canonical bad", lambda: base64.b64decode(b"Zh==", canonical=True))

# 2. b32encode / b32decode / b32hexencode / b32hexdecode
for s in samples:
    e32 = base64.b32encode(s)
    assert base64.b32decode(e32) == s
    assert base64.b32decode(e32.lower(), casefold=True) == s
    e32np = base64.b32encode(s, padded=False)
    assert base64.b32decode(e32np, padded=False) == s
    eh = base64.b32hexencode(s)
    assert base64.b32hexdecode(eh) == s
    assert base64.b32hexdecode(eh.lower(), casefold=True) == s
print("b32/b32hex all roundtrips ok:", len(samples))

print("b32 map01:", base64.b32decode(b"01======", map01=b"I"), base64.b32decode(b"01======", map01=b"L"))
print("b32 wrapcol:", base64.b32encode(b"0123456789", wrapcol=8))
check("b32 lower no casefold", lambda: base64.b32decode(b"my======"))

# 3. b16encode / b16decode (exercises bytes.translate(..., delete=...))
for s in samples:
    e16 = base64.b16encode(s)
    assert base64.b16decode(e16) == s
    assert base64.b16decode(e16.lower(), casefold=True) == s
print("b16 all roundtrips ok:", len(samples))
print("b16 wrapcol:", base64.b16encode(b"\x01\x02\x03\x04\x05", wrapcol=4))
print("b16 ignorechars:", base64.b16decode(b"68:65:6C:6C:6F", ignorechars=b":"))
check("b16 lower reject", lambda: base64.b16decode(b"68656c6c6f"))
check("b16 wrapcol neg", lambda: base64.b16encode(b"a", wrapcol=-1))

# 4. a85encode / a85decode / b85encode / b85decode / z85encode / z85decode
for s in samples:
    ea = base64.a85encode(s)
    assert base64.a85decode(ea) == s
    eaf = base64.a85encode(s, foldspaces=True, adobe=True, wrapcol=20)
    assert base64.a85decode(eaf, foldspaces=True, adobe=True) == s
    eb = base64.b85encode(s)
    assert base64.b85decode(eb) == s
    ez = base64.z85encode(s)
    assert base64.z85decode(ez) == s
print("a85/b85/z85 all roundtrips ok:", len(samples))

# 5. encodebytes / decodebytes / encode / decode
print("encodebytes empty:", repr(base64.encodebytes(b"")))
eb_big = base64.encodebytes(bytes(range(128)))
print("encodebytes lines:", len(eb_big.splitlines()), base64.decodebytes(eb_big) == bytes(range(128)))
check("encodebytes str err", lambda: base64.encodebytes("abc"))

src_io = io.BytesIO(bytes(range(200)))
enc_io = io.BytesIO()
dec_io = io.BytesIO()
base64.encode(src_io, enc_io)
enc_io.seek(0)
base64.decode(enc_io, dec_io)
print("stream encode/decode ok:", dec_io.getvalue() == bytes(range(200)), "enc_len:", len(enc_io.getvalue()))
