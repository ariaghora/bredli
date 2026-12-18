import re

m = re.match(r"(\w+)-(\d+)", "item-42 rest")
print("match:", m.group(0), m.group(1), m.group(2), m.groups(), m.span())

m2 = re.search(r"(?P<key>[a-z]+)=(?P<val>\d+)", "foo=123 bar=456")
print("search:", m2.group("key"), m2.group("val"), m2.groupdict(), m2.start(), m2.end())

print("fullmatch:", bool(re.fullmatch(r"\d+", "12345")), bool(re.fullmatch(r"\d+", "123a")))
print("findall:", re.findall(r"\d+", "a1 b22 c333"))
print("findall groups:", re.findall(r"([a-z])(\d)", "a1 b2 c3"))
print("finditer:", [x.group(0) for x in re.finditer(r"[A-Z][a-z]+", "Hello World Canopy")])
print("sub:", re.sub(r"\d+", "#", "a1 b22 c333"))
print("sub count:", re.sub(r"\d+", "#", "a1 b22 c333", count=2))
print("sub fn:", re.sub(r"\d+", lambda m: str(int(m.group(0)) * 2), "x=3 y=10"))
print("subn:", re.subn(r"[aeiou]", "*", "hello world"))
print("split:", re.split(r"[,;\s]+", "a, b;  c   d"))
print("split maxsplit:", re.split(r",", "a,b,c,d", maxsplit=2))

p = re.compile(r"^hello", re.IGNORECASE | re.MULTILINE)
print("flags:", p.findall("hi\nHELLO\nworld\nHello"))
print("bytes:", re.findall(rb"\d+", b"x10 y20 z30"))
print("escape:", re.escape("a.b+c*d?"))
try:
    re.compile(r"[unclosed")
except re.error as e:
    print("re.error:", type(e).__name__, e.msg)
