# Reading contradicted dict keys and values into typed slots: loop, get and pop.
# warning: 5: d is declared dict[str, int] at line 4, but str is stored here [-Wannotation]
# warning: 16: m is declared dict[int, str] at line 15, but float is used as a key here [-Wannotation]
d: dict[str, int] = {"a": 1}
d["b"] = "v"
print(d)
for k in d:
    s: str = k
    print(s)
y: int = d.get("b")
print(y)
z: int = d.pop("b")
print(z)
print(d)
m: dict[int, str] = {1: "a"}
m[2.5] = "b"
print(m)
for key in m:
    s2: str = key
    print(s2)
