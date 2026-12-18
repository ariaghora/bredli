import ctypes
import _ctypes
import os
from ctypes import (
    c_bool, c_char, c_wchar, c_byte, c_ubyte, c_short, c_ushort,
    c_int, c_uint, c_long, c_ulong, c_longlong, c_ulonglong,
    c_int8, c_uint8, c_int16, c_uint16, c_int32, c_uint32, c_int64, c_uint64,
    c_size_t, c_ssize_t, c_time_t,
    c_float, c_double, c_longdouble,
    c_float_complex, c_double_complex, c_longdouble_complex,
    c_char_p, c_wchar_p, c_void_p, py_object,
    Structure, Union, Array, POINTER, pointer, ARRAY,
    BigEndianStructure, LittleEndianStructure, BigEndianUnion, LittleEndianUnion,
    sizeof, alignment, addressof, byref, resize, cast,
    memmove, memset, string_at, wstring_at, memoryview_at,
    create_string_buffer, create_unicode_buffer,
    get_errno, set_errno, ArgumentError, CField,
)


def catch(fn):
    try:
        return ("OK", fn())
    except Exception as e:
        return ("ERR", type(e).__name__)


# 1. SymPy's exact import path + basic module surface
print("sympy-import:", sizeof(c_long), alignment(c_long), issubclass(ArgumentError, Exception))
print("uname-ok:", isinstance(os.uname().sysname, str) and len(os.uname().release) > 0)

# 2. All scalar types: sizeof, alignment, default repr, bool
scalars = [
    ("c_bool", c_bool), ("c_char", c_char), ("c_wchar", c_wchar),
    ("c_byte", c_byte), ("c_ubyte", c_ubyte),
    ("c_short", c_short), ("c_ushort", c_ushort),
    ("c_int", c_int), ("c_uint", c_uint),
    ("c_long", c_long), ("c_ulong", c_ulong),
    ("c_longlong", c_longlong), ("c_ulonglong", c_ulonglong),
    ("c_int8", c_int8), ("c_uint8", c_uint8),
    ("c_int16", c_int16), ("c_uint16", c_uint16),
    ("c_int32", c_int32), ("c_uint32", c_uint32),
    ("c_int64", c_int64), ("c_uint64", c_uint64),
    ("c_size_t", c_size_t), ("c_ssize_t", c_ssize_t), ("c_time_t", c_time_t),
    ("c_float", c_float), ("c_double", c_double), ("c_longdouble", c_longdouble),
    ("c_float_complex", c_float_complex), ("c_double_complex", c_double_complex),
    ("c_longdouble_complex", c_longdouble_complex),
    ("c_char_p", c_char_p), ("c_wchar_p", c_wchar_p),
    ("c_void_p", c_void_p), ("py_object", py_object),
]
for name, cls in scalars:
    inst = cls()
    print("scalar:", name, sizeof(cls), sizeof(inst), alignment(cls), alignment(inst), bool(inst), repr(inst))

# 3. Scalar .value wrapping, conversion, and mutation
print("wrap-bool:", c_bool(0).value, c_bool(2).value, c_bool("").value, c_bool("x").value)
print("wrap-byte:", c_byte(127).value, c_byte(128).value, c_byte(-129).value, c_byte(256).value)
print("wrap-ubyte:", c_ubyte(-1).value, c_ubyte(255).value, c_ubyte(256).value)
print("wrap-short:", c_short(32767).value, c_short(32768).value, c_short(-32769).value)
print("wrap-ushort:", c_ushort(-1).value, c_ushort(65536).value)
print("wrap-int:", c_int(2**31 - 1).value, c_int(2**31).value, c_int(-2**31 - 1).value)
print("wrap-uint:", c_uint(-1).value, c_uint(2**32).value)
print("wrap-long:", c_long(2**63 - 1).value, c_long(2**63).value, c_long(-2**63).value)
print("wrap-ulong:", c_ulong(-1).value, c_ulong(2**64 - 1).value, c_ulong(2**64).value)
print("wrap-char:", c_char(b"A").value, c_char(66).value, repr(c_char(b"Z")))
print("wrap-wchar:", c_wchar("A").value, c_wchar("\u00e9").value, repr(c_wchar("Q")))
print("wrap-float:", c_float(1.5).value, c_double(-3.25).value, c_longdouble(2.5).value)
print("wrap-complex:", c_float_complex(1.5 - 2.5j).value, c_double_complex(3.0 + 4.0j).value, c_longdouble_complex(-1j).value)
print("wrap-voidp:", c_void_p(None).value, c_void_p(0).value, c_void_p(0x1234).value, c_void_p(-1).value)
print("wrap-charp:", c_char_p(None).value, c_char_p(b"hello").value)
print("wrap-wcharp:", c_wchar_p(None).value, c_wchar_p("hello \u03b1").value)
po = py_object([1, 2, 3])
print("wrap-pyobj:", po.value, repr(po))
po.value = {"k": 7}
print("wrap-pyobj-set:", po.value)
print("wrap-pyobj-null:", catch(lambda: py_object().value))

ci = c_int(0x04030201)
print("bytes-int:", bytes(ci).hex(), bytearray(ci).hex(), bytes(memoryview(ci)).hex())
mv = memoryview_at(addressof(ci), 4)
mv[0] = 0xAA
print("mv-mutate:", hex(ci.value))

# 4. Structure: padding, alignment, CField, bitfields, _pack_, subclassing, _anonymous_, late _fields_
class Point(Structure):
    _fields_ = [("tag", c_byte), ("x", c_int), ("y", c_double)]

print("point-layout:", sizeof(Point), alignment(Point),
      Point.tag.offset, Point.tag.size, Point.x.offset, Point.x.size, Point.y.offset, Point.y.size)
print("point-cfield:", isinstance(Point.x, CField), repr(Point.x),
      Point.x.byte_offset, Point.x.byte_size, Point.x.bit_offset, Point.x.bit_size, Point.x.is_bitfield)
pt = Point(7, 100, 2.5)
print("point-val:", pt.tag, pt.x, pt.y)
pt2 = Point(y=9.5, x=-5)
print("point-kw:", pt2.tag, pt2.x, pt2.y)
print("point-err:", catch(lambda: Point(1, 2, 3.0, 4)), catch(lambda: Point(1, tag=2)))

class Bits(Structure):
    _fields_ = [("a", c_uint, 3), ("b", c_uint, 5), ("c", c_int, 4), ("flag", c_uint, 1)]

bs = Bits(a=5, b=20, c=-3, flag=1)
print("bits-layout:", sizeof(Bits), alignment(Bits),
      Bits.a.offset, Bits.a.bit_offset, Bits.a.bit_size, Bits.a.is_bitfield,
      Bits.b.bit_offset, Bits.b.bit_size, Bits.c.bit_offset, Bits.c.bit_size)
print("bits-val:", bs.a, bs.b, bs.c, bs.flag)
bs.a = 9
bs.c = 7
print("bits-wrap:", bs.a, bs.b, bs.c, bs.flag)

class Packed(Structure):
    _layout_ = "ms"
    _pack_ = 1
    _fields_ = [("a", c_byte), ("b", c_int), ("c", c_short)]

print("packed:", sizeof(Packed), alignment(Packed), Packed.a.offset, Packed.b.offset, Packed.c.offset)

class BaseS(Structure):
    _fields_ = [("x", c_int)]

class DerivedS(BaseS):
    _fields_ = [("y", c_int)]

ds = DerivedS(11, 22)
print("derived:", sizeof(DerivedS), DerivedS.x.offset, DerivedS.y.offset, ds.x, ds.y)

class InnerS(Structure):
    _fields_ = [("u", c_int), ("v", c_int)]

class OuterS(Structure):
    _anonymous_ = ("inner",)
    _fields_ = [("inner", InnerS), ("w", c_int)]

os_inst = OuterS(u=7, v=8, w=9)
print("anon:", os_inst.u, os_inst.v, os_inst.w, os_inst.inner.u, OuterS.u.offset, OuterS.v.offset)

class LateS(Structure):
    pass

LateS._fields_ = [("a", c_int16), ("b", c_int32)]
ls = LateS(3, 4)
print("late:", sizeof(LateS), LateS.a.offset, LateS.b.offset, ls.a, ls.b)
print("late-final:", catch(lambda: setattr(LateS, "_fields_", [])))

# 5. Union
class U(Union):
    _fields_ = [("i", c_uint32), ("b", c_ubyte * 4), ("f", c_float)]

u = U(i=0x04030201)
print("union:", sizeof(U), alignment(U), hex(u.i), list(u.b))
u.b[0] = 0xFF
print("union-mut:", hex(u.i))
u.f = 1.0
print("union-float:", hex(u.i))

# 6. Endianness (BigEndianStructure / LittleEndianStructure / BigEndianUnion / LittleEndianUnion)
class BES(BigEndianStructure):
    _fields_ = [("a", c_uint16), ("b", c_uint32), ("c", c_uint16 * 2)]

bes = BES(0x1234, 0x12345678, (0xABCD, 0xEF01))
print("be-struct:", hex(bes.a), hex(bes.b), [hex(v) for v in bes.c], bytes(bes).hex())

class LES(LittleEndianStructure):
    _fields_ = [("a", c_uint16), ("b", c_uint32)]

les = LES(0x1234, 0x12345678)
print("le-struct:", hex(les.a), hex(les.b), bytes(les).hex())

class BEU(BigEndianUnion):
    _fields_ = [("v", c_uint32), ("b", c_ubyte * 4)]

beu = BEU(v=0x11223344)
print("be-union:", hex(beu.v), list(beu.b))

class LEU(LittleEndianUnion):
    _fields_ = [("v", c_uint32), ("b", c_ubyte * 4)]

leu = LEU(v=0x11223344)
print("le-union:", hex(leu.v), list(leu.b))

# 7. Arrays, 2D arrays, array of structs, string/unicode buffers
A4 = c_int * 4
print("arr-cache:", A4 == (4 * c_int), A4 == ARRAY(c_int, 4), sizeof(A4), alignment(A4))
a4 = A4(10, 20, 30)
print("arr-ops:", len(a4), list(a4), a4[0], a4[-1], a4[1:3])
a4[1:3] = [200, 300]
print("arr-slice-set:", list(a4))
print("arr-oob:", catch(lambda: a4[4]), catch(lambda: A4(1, 2, 3, 4, 5)))

M23 = (c_int * 3) * 2
m23 = M23((1, 2, 3), (4, 5, 6))
print("arr-2d:", sizeof(M23), [list(row) for row in m23])

pts = (Point * 2)(Point(1, 2, 3.0), Point(4, 5, 6.0))
pts[1].x = 555
print("arr-struct:", pts[0].x, pts[1].x)

sb = create_string_buffer(b"hello", 10)
print("strbuf:", len(sb), sizeof(sb), sb.value, sb.raw, sb[0], sb[0:5], bytes(sb))
sb.value = b"hi"
print("strbuf-val:", sb.value, sb.raw)
sb.raw = b"abcde"
print("strbuf-raw:", sb.value, sb.raw)

ub = create_unicode_buffer("hi\u00e9", 6)
print("unibuf:", len(ub), ub.value, ub[0], ub[0:3])
ub.value = "ok"
print("unibuf-val:", ub.value)

# 8. Pointers, byref, addressof, cast, memmove, memset, string_at, wstring_at, memoryview_at
x = c_int(42)
p = pointer(x)
print("ptr:", bool(p), repr(p.contents), p[0], addressof(p.contents) == addressof(x))
p[0] = 99
print("ptr-write:", x.value)
np = POINTER(c_int)()
print("null-ptr:", bool(np), catch(lambda: np.contents), catch(lambda: np[0]))

p_arr = cast(a4, POINTER(c_int))
print("ptr-arr:", p_arr[0], p_arr[1], p_arr[0:4])

buf1 = create_string_buffer(b"abcdef")
buf2 = create_string_buffer(10)
memmove(buf2, buf1, 6)
print("memmove:", buf2.value)
memset(byref(buf2, 2), ord("X"), 3)
print("memset:", buf2.value)
print("string-at:", string_at(buf2), string_at(buf2, 4))
print("wstring-at:", wstring_at(ub), wstring_at(ub, 2))
mv_at = memoryview_at(addressof(buf2), 6)
print("mv-at:", bytes(mv_at))
mv_at[0] = ord("Z")
print("mv-at-mut:", buf2.value)

cp = cast(buf2, c_char_p)
print("cast-charp:", cp.value)
ub_p = cast(byref(x), POINTER(c_ubyte))
print("cast-ubyte:", ub_p[0], ub_p[1], ub_p[2], ub_p[3])

# 9. from_buffer, from_buffer_copy, from_address, resize, errno, buffer_info
ba = bytearray(b"\x01\x00\x00\x00\x02\x00\x00\x00")
fb1 = c_int.from_buffer(ba)
fb2 = c_int.from_buffer(ba, 4)
print("from-buf:", fb1.value, fb2.value)
fb1.value = 10
print("from-buf-mut:", list(ba))
fbc = c_int.from_buffer_copy(bytes(ba), 4)
print("from-buf-copy:", fbc.value)
fa = c_int.from_address(addressof(x))
print("from-addr:", fa.value)
fa.value = 777
print("from-addr-mut:", x.value)
print("from-buf-small:", catch(lambda: c_int.from_buffer(bytearray(2))))

rb = create_string_buffer(b"abc", 4)
resize(rb, 16)
print("resize:", sizeof(rb), len(rb), rb.value, catch(lambda: resize(rb, 2)))

old_e = set_errno(42)
print("errno:", old_e, get_errno(), set_errno(0), get_errno())
print("bufinfo:", _ctypes.buffer_info(c_int), _ctypes.buffer_info(c_int * 4))
