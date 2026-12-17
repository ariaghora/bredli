# dict views in every position that consumes them (no set operator, no storage); compared with python3
d = {"a": 1, "b": 2}
e = {"b": 5, "z": 6}
for k in d.keys():
    print(k)
for v in d.values():
    print(v)
for it in d.items():
    print(it)
print(list(d.values()), len(d.keys()), "a" in d.keys(), 2 in d.values(), ("a", 1) in d.items(), "a" not in d.keys())
print(sum(d.values()), min(d.values()), max(d.keys()), tuple(d.items()))
print([k for k in d.keys()], [v + 1 for v in d.values() if v > 1])
ks = d.keys()
vs = d.values()
print(ks)
print(vs, d.items())
print(str(ks), repr(ks), bool(ks), len(ks), "b" in ks)
for k in ks:
    print(k)
ks2 = ks
print(list(ks2))
d["q"] = 9
print(len(ks), list(ks))
if ks:
    print("yes")
print(not ks)
print(d.keys() == e.keys(), d.keys() == d.keys(), d.values() == d.values(), d.items() == d.items(), d.keys() != e.keys())
print(ks == ks)
d.keys()
x = y = d.items()
print(x, y)
def f() -> None:
    inner = d.keys()
    for k in inner:
        print(k)
    print(sum(d.values()))
f()
rows = [{"a": 1}, {"b": 2}]
for r in rows:
    for k in r.keys():
        print(k)
    print(len(r.items()))
rk = rows[0].keys()
print(rk)
