import math
import _struct
import struct

# 1. Module exports, doc, cache, error hierarchy
print("all:", struct.__all__)
print("same-cls:", struct.Struct is _struct.Struct, struct.error is _struct.error)
print("err-sub:", issubclass(struct.error, Exception), issubclass(_struct.error, Exception))
print("doc-ok:", isinstance(struct.__doc__, str) and len(struct.__doc__) > 100 and struct.__doc__ == _struct.__doc__)
print("clearcache:", struct._clearcache(), _struct._clearcache())


def catch(fn):
    try:
        r = fn()
        return ("OK", r)
    except Exception as e:
        return ("ERR", type(e).__name__)


# 2. Byte orders, alignment, whitespace, repeat counts, bytes format
for fmt in [
    "", "x", "5x", "0x", "0i", "bi", "ib", "ib0i", "b0d", "b5x",
    "b0s", "b0p", "be", "b0e", "b?", "b0?", "bF", "bD", "b0F", "b0D",
    "b0P", "b0n", "b0N",
    "@c", "@b", "@B", "@?", "@h", "@H", "@i", "@I", "@l", "@L", "@q", "@Q",
    "@n", "@N", "@P", "@e", "@f", "@d", "@F", "@D",
    "=c", "=b", "=B", "=?", "=h", "=H", "=i", "=I", "=l", "=L", "=q", "=Q",
    "=e", "=f", "=d", "=F", "=D",
    "<bi", ">bi", "!bi", "=bi",
    " i ", "<\t h \n\r\v\f I ",
]:
    print("sz", repr(fmt), struct.calcsize(fmt))

print("bytes-fmt:", struct.calcsize(b"<2hi"), struct.Struct(b"<2hi").format)

# 3. Pack / unpack roundtrips for all integer, bool, char, string, pascal formats
print("empty:", struct.pack(""), struct.unpack("", b""))
print("le-int:", struct.pack("<bBhHiIlLqQ", -128, 255, -32768, 65535, -2147483648, 4294967295, -1, 0xFFFFFFFF, -2**63, 2**64 - 1).hex())
print("le-int-u:", struct.unpack("<bBhHiIlLqQ", struct.pack("<bBhHiIlLqQ", -128, 255, -32768, 65535, -2147483648, 4294967295, -1, 0xFFFFFFFF, -2**63, 2**64 - 1)))
print("be-int:", struct.pack(">bBhHiIlLqQ", 127, 0, 32767, 0, 2147483647, 1, 0x12345678, 0x89ABCDEF, 2**63 - 1, 2**63 + 12345).hex())
print("be-int-u:", struct.unpack(">bBhHiIlLqQ", struct.pack(">bBhHiIlLqQ", 127, 0, 32767, 0, 2147483647, 1, 0x12345678, 0x89ABCDEF, 2**63 - 1, 2**63 + 12345)))
print("net-int:", struct.pack("!HI", 0x1234, 0xDEADBEEF).hex(), struct.unpack("!HI", struct.pack("!HI", 0x1234, 0xDEADBEEF)))
print("std-int:", struct.unpack("=hHiIlLqQ", struct.pack("=hHiIlLqQ", -1, 1, -2, 2, -3, 3, -4, 4)))
print("native-nNP:", struct.unpack("@nNP", struct.pack("@nNP", -42, 123456789, 0x123456789ABC)))

# Bool ?
print("bool-p:", struct.pack("4?", False, True, [], [1]).hex())
print("bool-u:", struct.unpack("4?", b"\x00\x01\x02\xff"))

# Char c and pad x
print("char:", struct.pack("2cx2c", b"A", b"B", b"C", b"D"), struct.unpack("2cx2c", b"AB\xffCD"))
print("char-0:", struct.pack("0c"), struct.unpack("0c", b""))

# Bytes s and Pascal p
print("s-pad:", struct.pack("5s", b"hi"), struct.unpack("5s", struct.pack("5s", b"hi")))
print("s-trunc:", struct.pack("3s", b"abcdef"), struct.pack("3s", bytearray(b"xy")))
print("s-0:", struct.pack("0s", b"abc"), struct.unpack("0s", b""))
print("p-0:", struct.pack("0p", b"abc"), struct.unpack("0p", b""))
print("p-1:", struct.pack("1p", b"abc"), struct.unpack("1p", b"\x05"))
print("p-5:", struct.pack("5p", b"ab"), struct.unpack("5p", struct.pack("5p", b"ab")))
print("p-5-ba:", struct.pack("5p", bytearray(b"ab")))
print("p-5-trunc:", struct.pack("5p", b"abcdef"), struct.unpack("5p", b"\x09abcd"))
p300 = struct.pack("300p", b"z" * 270)
print("p-300:", len(p300), p300[0], len(struct.unpack("300p", p300)[0]))

# 4. IEEE-754 half-precision (e), float (f), double (d), complex (F, D)
half_cases = [
    0.0, -0.0, 1.0, -1.0, 0.5, 65504.0, -65504.0,
    2.0**-14,
    2.0**-14 - 2.0**-25,
    2.0**-14 - 2.0**-24,
    2.0**-24,
    2.0**-25,
    2.0**-25 + 2.0**-30,
    3.0 * 2.0**-25,
    1.0 + 2.0**-11,
    1.0 + 3.0 * 2.0**-11,
    65519.99999,
    float("inf"), float("-inf"),
]
for v in half_cases:
    b_le = struct.pack("<e", v)
    b_be = struct.pack(">e", v)
    u_le = struct.unpack("<e", b_le)[0]
    u_be = struct.unpack(">e", b_be)[0]
    print("half:", b_le.hex(), b_be.hex(), u_le, math.copysign(1.0, u_le), u_le == u_be)

hn = struct.pack("<e", float("nan"))
hnu = struct.unpack("<e", hn)[0]
print("half-nan:", math.isnan(hnu))
print("half-ovf:", catch(lambda: struct.pack("<e", 65520.0)), catch(lambda: struct.pack("@e", -65520.0)))

print("fd-le:", struct.pack("<fd", 1.5, -2.25).hex(), struct.unpack("<fd", struct.pack("<fd", 1.5, -2.25)))
print("fd-be:", struct.pack(">fd", -0.0, float("inf")).hex())
fdu = struct.unpack(">fd", struct.pack(">fd", -0.0, float("-inf")))
print("fd-be-u:", math.copysign(1.0, fdu[0]), fdu[1])
print("f-ovf:", catch(lambda: struct.pack("<f", 1e300)), catch(lambda: struct.pack("@f", 1e300)))
print("f-inf:", struct.unpack("<f", struct.pack("<f", float("inf"))))
print("big-to-f:", catch(lambda: struct.pack("<f", 10**400)), catch(lambda: struct.pack("<d", 10**400)), catch(lambda: struct.pack("<e", 10**400)))
print("big-ok-d:", struct.unpack("<d", struct.pack("<d", 10**300))[0] == float(10**300))

# Complex F and D
print("FD-le:", struct.unpack("<FD", struct.pack("<FD", 1.5 - 2.5j, -3.25 + 4.75j)))
print("FD-be:", struct.unpack(">FD", struct.pack(">FD", 3, 2.5)))


class MyIdx:
    def __index__(self) -> int:
        return 42


class MyFlt:
    def __float__(self) -> float:
        return 3.5


class MyCx:
    def __complex__(self) -> complex:
        return 2.0 - 5.0j


print("dunder-pack:", struct.unpack("<iffF", struct.pack("<iffF", MyIdx(), MyIdx(), MyFlt(), MyCx())))

# 5. Struct object, properties, repr, sizeof, methods
s = struct.Struct("<2hI")
print("Struct:", repr(s), s.format, s.size, getattr(s, "__sizeof__")() > 0)
s_kw = struct.Struct(format=">H")
print("Struct-kw:", s_kw.format, s_kw.size, s == struct.Struct("<2hI"))


def set_fmt():
    s.format = "i"


def set_sz():
    s.size = 4


print("ro-props:", catch(set_fmt), catch(set_sz))
packed = s.pack(-10, 20, 300000)
print("s-unpack:", s.unpack(packed), s.unpack(bytearray(packed)), s.unpack(memoryview(packed)))

# 6. pack_into, unpack_from, buffers (bytearray, memoryview)
buf = bytearray(b"\xff" * 16)
struct.pack_into("@bxi", buf, 0, 1, 2)
print("pad-zero:", buf[:10].hex())

buf2 = bytearray(b"\xff" * 12)
struct.pack_into("@ib0i", buf2, 0, 7, 9)
print("trail-pad-zero:", buf2[:10].hex())

ba = bytearray(16)
s.pack_into(ba, 2, -5, 6, 70000)
print("pack_into-ba:", s.unpack_from(ba, 2), struct.unpack_from("<2hI", buffer=ba, offset=2))
print("unpack_from-def:", struct.unpack_from("<H", ba))
print("unpack_from-kw:", s.unpack_from(buffer=memoryview(ba), offset=2))

mv = memoryview(ba)
struct.pack_into("<I", mv, -4, 0xCAFEBABE)
print("pack_into-neg:", hex(struct.unpack_from("<I", mv, -4)[0]))
print("pack_into-idx:", struct.pack_into("<B", ba, MyIdx() - 42, 0xAB), ba[0])
print("zero-at-end:", struct.unpack_from("", b"abcd", 4), struct.pack_into("", ba, 16))

# 7. iter_unpack
data = struct.pack("<3H", 10, 20, 30)
it = struct.iter_unpack("<H", data)
print("iter-self:", iter(it) is it, getattr(it, "__length_hint__")())
print("iter-next:", next(it), getattr(it, "__length_hint__")())
print("iter-rest:", list(it), getattr(it, "__length_hint__")())
print("iter-exhaust:", catch(lambda: next(it)))
print("iter-ba:", list(struct.Struct("<H").iter_unpack(bytearray(data))))
print("iter-mv:", list(struct.iter_unpack("<H", memoryview(data))))
print("iter-empty:", list(struct.iter_unpack("<H", b"")))

# 8. Error handling parity
strided_mv = memoryview(bytearray(b"a1b2c3d4"))[::2]
errs = [
    ("ws-before-order", lambda: struct.calcsize(" <i")),
    ("ws-after-count", lambda: struct.calcsize("2 i")),
    ("double-order", lambda: struct.calcsize("<<i")),
    ("trailing-count", lambda: struct.calcsize("256")),
    ("bad-char", lambda: struct.calcsize("z")),
    ("non-native-n", lambda: struct.calcsize("=n")),
    ("non-native-N", lambda: struct.calcsize("<N")),
    ("non-native-P", lambda: struct.calcsize(">P")),
    ("non-ascii-str", lambda: struct.Struct("\u00fc")),
    ("non-ascii-bytes", lambda: struct.Struct(b"\x80")),
    ("bad-fmt-type", lambda: struct.Struct(bytearray(b"i"))),
    ("huge-repeat", lambda: struct.calcsize("999999999999999999999999999i")),
    ("pack-few", lambda: struct.pack("<ii", 1)),
    ("pack-many", lambda: struct.pack("<i", 1, 2)),
    ("pack-float-as-int", lambda: struct.pack("<i", 1.5)),
    ("pack-b-range", lambda: struct.pack("<b", 128)),
    ("pack-B-neg", lambda: struct.pack("<B", -1)),
    ("pack-Q-ovf", lambda: struct.pack("<Q", 1 << 64)),
    ("pack-Q-neg", lambda: struct.pack("<Q", -1)),
    ("pack-c-ba", lambda: struct.pack("c", bytearray(b"a"))),
    ("pack-c-2", lambda: struct.pack("c", b"ab")),
    ("pack-s-mv", lambda: struct.pack("2s", memoryview(b"ab"))),
    ("pack-0s-bad", lambda: struct.pack("0s", 123)),
    ("pack-0p-bad", lambda: struct.pack("0p", 123)),
    ("unpack-short", lambda: struct.unpack("<i", b"12")),
    ("unpack-from-oob", lambda: struct.unpack_from("<i", b"1234", 2)),
    ("unpack-from-neg-oob", lambda: struct.unpack_from("<i", b"1234", -5)),
    ("unpack-from-neg-short", lambda: struct.unpack_from("<i", b"1234", -2)),
    ("pack-into-ro-bytes", lambda: struct.pack_into("<i", b"1234", 0, 1)),
    ("pack-into-ro-mv", lambda: struct.pack_into("<i", memoryview(b"1234"), 0, 1)),
    ("pack-into-strided", lambda: struct.pack_into("2s", strided_mv, 0, b"xy")),
    ("pack-into-oob", lambda: struct.pack_into("<i", bytearray(4), 1, 1)),
    ("pack-into-neg-oob", lambda: struct.pack_into("<i", bytearray(4), -5, 1)),
    ("unpack-strided", lambda: struct.unpack("4s", strided_mv)),
    ("unpack-from-strided", lambda: struct.unpack_from("2s", strided_mv, 0)),
    ("iter-strided", lambda: struct.iter_unpack("2s", strided_mv)),
    ("iter-zero", lambda: struct.iter_unpack("", b"")),
    ("iter-bad-mult", lambda: struct.iter_unpack("<i", b"123")),
]
for label, fn in errs:
    print("err", label, catch(fn))
