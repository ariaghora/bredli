# Differential test for codecs.CodecInfo, encode/decode kwargs, re on str subclass, and __doc__
import codecs
import re

ci = codecs.lookup("utf-8")
print("ci_tuple:", isinstance(ci, tuple), len(ci))
print("ci_name:", ci.name, ci._is_text_encoding)
enc_fn, dec_fn, sr, sw = ci
print("ci_enc:", enc_fn("hello"), ci.encode("hello"))
print("ci_dec:", dec_fn(b"hello"), ci.decode(b"hello"))

print("str_kw:", "café".encode(encoding="utf-8", errors="strict"))
print("str_err_kw:", "café".encode(encoding="ascii", errors="ignore"))
print("bytes_kw:", b"caf\xc3\xa9".decode(encoding="utf-8", errors="strict"))
print("ba_kw:", bytearray(b"hello").decode(encoding="ascii", errors="replace"))
print("codecs_kw:", codecs.encode("hi", encoding="utf-8", errors="strict"))
print("codecs_dec_kw:", codecs.decode(b"hi", encoding="utf-8", errors="strict"))


class SubStr(str):
    pass


s = SubStr("abc-123-def")
m = re.search(r"(\d+)", s)
print("re_substr:", m.group(1) if m else None, re.findall(r"[a-z]+", s))


class NoDoc:
    pass


dyn_s: object = "x"
print("nodoc:", NoDoc().__doc__, isinstance(getattr(dyn_s, "__doc__"), (str, type(None))))
