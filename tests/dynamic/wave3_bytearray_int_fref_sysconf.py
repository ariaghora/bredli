# Wave 3: bytearray.take_bytes, memoryview.cast, int(s, base) big-int + uuid, ForwardRef, os.sysconf.
import annotationlib
import os
import struct
import typing
import uuid

# 1. bytearray.take_bytes
b = bytearray(b"abcdef")
print("tb_2:", b.take_bytes(2), b)
print("tb_0:", b.take_bytes(0), b)
print("tb_neg1:", b.take_bytes(-1), b)
print("tb_all:", b.take_bytes(), b)

b2 = bytearray(b"hello")
print("tb_none:", b2.take_bytes(None), b2)


class Idx2:
    def __index__(self):
        return 2


b3 = bytearray(b"wxyz")
print("tb_idx:", b3.take_bytes(Idx2()), b3)
print("tb_bool:", b3.take_bytes(True), b3)

b4 = bytearray(b"abc")
mv = memoryview(b4)
for arg in ("bad", 10, -4, 0, None):
    try:
        b4.take_bytes(arg)
    except Exception as e:
        print("tb_exp:", repr(arg), type(e).__name__, str(e))
mv.release()
print("tb_released:", b4.take_bytes(2), b4)

# memoryview.cast('B') and cast('I')
raw = struct.pack("=3I", 10, 20, 30)
mvi = memoryview(raw).cast("I")
print("mv_cast_I:", mvi.format, mvi.itemsize, len(mvi), mvi.nbytes, mvi.tolist(), mvi[1])
mvb = mvi.cast("B")
print("mv_cast_B:", mvb.format, mvb.itemsize, len(mvb), mvb.nbytes)

# 2. int(s, base) arbitrary-precision big-int + uuid
h128 = "ffffffffffffffffffffffffffffffff"
print("int_h128:", int(h128, 16))
print("int_h128_b:", int(h128.encode(), 16))
print("int_base0:", int("  -0x_ffff_ffff_ffff_ffff_ffff  ", 0))
print("int_bin100:", int("0b" + "1" * 100, 2))
print("int_base36:", int("zzzzzzzzzzzzzzzzzzzz", 36))
print("int_bytes1:", int(b"123456789012345678901234567890"))

u = uuid.UUID("12345678-1234-5678-1234-567812345678")
u4 = uuid.uuid4()
k_hex = "hex"
print("uuid:", str(u), u.int, getattr(u, k_hex), len(str(u4)), u4.version)

# 3. ForwardRef.__forward_code__ & evaluate
fr = typing.ForwardRef("list[int]")
print("fr:", repr(fr), fr.__forward_arg__, fr.__forward_code__ is not None, eval(fr.__forward_code__))
fr2 = annotationlib.ForwardRef("1 + 2", module="m", is_class=True)
print("fr2:", repr(fr2), fr2.evaluate())
fr_bad = annotationlib.ForwardRef("def bad(")
try:
    _ = fr_bad.__forward_code__
except SyntaxError as e:
    print("fr_bad:", "Forward reference must be an expression" in str(e))

# 4. os.sysconf & os.sysconf_names
print(
    "sysconf_ps:",
    "SC_PAGESIZE" in os.sysconf_names,
    os.sysconf("SC_PAGESIZE") == os.sysconf(os.sysconf_names["SC_PAGESIZE"]),
    os.sysconf("SC_PAGESIZE") > 0,
)
print("sysconf_open:", os.sysconf("SC_OPEN_MAX") > 0)
print("sysconf_cpu:", os.sysconf("SC_NPROCESSORS_ONLN") > 0)
for bad in ("NO_SUCH_CONF", 999999, 1.5):
    try:
        os.sysconf(bad)
    except Exception as e:
        print("sysconf_err:", repr(bad), type(e).__name__)
