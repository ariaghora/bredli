import json
import os

data = {
    "name": "canopy",
    "version": 3,
    "pi": 3.14159,
    "active": True,
    "empty": None,
    "items": [1, "two", {"nested": [False, -42]}],
    "unicode": "caf\u00e9 \u4e16\u754c \U0001f680",
    "escapes": "a\nb\tc\"d\\e",
}
s = json.dumps(data, sort_keys=True)
print("dumps:", s)
print("roundtrip:", json.loads(s) == data)
print("ensure_ascii=False:", json.dumps({"u": "caf\u00e9 \u4e16\u754c"}, ensure_ascii=False))
print("indent:", json.dumps({"b": [1, 2], "a": True}, indent=2, sort_keys=True))
print("separators:", json.dumps({"a": 1, "b": [2, 3]}, separators=(",", ":")))
print("default:", json.dumps({"s": {3, 1, 2}}, default=lambda o: sorted(o)))
print("object_hook:", json.loads('{"x": 1, "y": 2}', object_hook=lambda d: sorted(d.items())))
print("nan/inf:", json.dumps([float("nan"), float("inf"), float("-inf")]))
try:
    json.dumps(float("nan"), allow_nan=False)
except ValueError as e:
    print("no_nan:", type(e).__name__, e)
try:
    json.loads('{"a": [1, 2,]}')
except json.JSONDecodeError as e:
    print("decode_err:", type(e).__name__, e.lineno, e.colno, e.pos)
print("bytes input:", json.loads(b'{"k": [1, 2, 3]}'))

fname = "canopy_json_io_tmp.json"
with open(fname, "w", encoding="utf-8") as f:
    json.dump({"ok": [1, 2, 3]}, f, sort_keys=True)
with open(fname, "r", encoding="utf-8") as f:
    loaded = json.load(f)
os.unlink(fname)
print("file io:", loaded)
