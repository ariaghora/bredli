# Differential test for native `marshal` and unmodified CPython 3.15.3 `Lib/importlib/`.
import io
import math
import marshal
import importlib
import importlib.machinery
from importlib import import_module

# 1. marshal.version & round-trips for all supported types
print("version:", marshal.version)

values = [
    None,
    False,
    True,
    Ellipsis,
    StopIteration,
    0,
    1,
    -1,
    42,
    -(1 << 31),
    (1 << 31) - 1,
    1 << 31,
    -(1 << 31) - 1,
    (1 << 63) - 1,
    -(1 << 63),
    1 << 64,
    -(1 << 100) + 123456789,
    (1 << 200) - 1,
    0.0,
    1.5,
    -2.25,
    float("inf"),
    float("-inf"),
    1 + 2j,
    -3.5 + 0.25j,
    b"",
    b"hello\x00world",
    "",
    "ascii",
    "h\u00e9llo\u2603",
    "a" * 300,
    (),
    (1, "two", (3, 4)),
    [],
    [1, [2, 3], "x"],
    {},
    {"a": 1, "b": [2, 3], (4, 5): "nested"},
    set(),
    {1, 2, 3},
    frozenset(),
    frozenset(["x", "y"]),
]

for ver in (0, 2, 3, 4, 6):
    ok = True
    for v in values:
        b = marshal.dumps(v, ver)
        got = marshal.loads(b)
        if got != v or type(got) != type(v):
            print("MISMATCH ver", ver, repr(v), "got", repr(got))
            ok = False
    print("roundtrip ver", ver, ok)

# NaN & -0.0 preservation
nan_rt = marshal.loads(marshal.dumps(float("nan")))
print("nan:", math.isnan(nan_rt))
negz_rt = marshal.loads(marshal.dumps(-0.0))
print("negzero:", math.copysign(1.0, negz_rt))

# 2. Cross-load exact CPython 3.15.3 wire bytes (including FLAG_REF / TYPE_REF)
# CPython 3.15.3 marshal.dumps(('abc', 'abc', 2**31, {'k': True}), 6)
cp_wire = bytes.fromhex("a904da036162637201000000ec03000000000000000200fbda016b5430")
print("cpython wire:", marshal.loads(cp_wire))

# 3. Streaming dump / load with BytesIO (multiple sequential objects)
buf = io.BytesIO()
marshal.dump([1, 2, 3], buf)
marshal.dump({"k": (1 << 80)}, buf)
marshal.dump("done", buf)
buf.seek(0)
print("stream1:", marshal.load(buf))
print("stream2:", marshal.load(buf))
print("stream3:", marshal.load(buf))

# 4. Error handling
for label, fn in [
    ("eof", lambda: marshal.loads(b"")),
    ("trunc int", lambda: marshal.loads(b"i\x01\x02")),
    ("bad type", lambda: marshal.loads(b"!")),
    ("bad ref", lambda: marshal.loads(b"r\x09\x00\x00\x00")),
    ("unmarshallable", lambda: marshal.dumps(object())),
    ("disallow code", lambda: marshal.loads(b"c", allow_code=False)),
]:
    try:
        fn()
        print(label, "NO_ERR")
    except Exception as e:
        print(label, type(e).__name__)

# 5. Unmodified Lib/importlib + importlib.machinery + import_module
print("importlib:", importlib.__name__)
print("machinery:", importlib.machinery.__name__)
print("suffixes:", len(importlib.machinery.SOURCE_SUFFIXES) > 0, ".py" in importlib.machinery.SOURCE_SUFFIXES)
importlib.invalidate_caches()
msys = import_module("sys")
mmar = import_module("marshal")
mwrn = import_module("_warnings")
print("import_module:", msys.__name__, msys.byteorder, mmar.__name__, mmar.version, mwrn.__name__)
try:
    import_module("nonexistent_module_xyz_12345")
    print("missing NO_ERR")
except ModuleNotFoundError as e:
    print("missing ModuleNotFoundError:", e.name)
