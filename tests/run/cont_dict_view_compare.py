# dict views compare like CPython: keys()/items() like sets, values() by identity, never equal to lists or tuples
d: dict[int, str] = {1: "a", 2: "b"}
e: dict[int, str] = {1: "a", 2: "b"}
f: dict[int, str] = {2: "b", 1: "a"}
g: dict[int, str] = {1: "a", 2: "c"}
s: set[int] = {1, 2}
fs: frozenset[int] = frozenset({1, 2})
l: list[int] = [1, 2]
t: tuple[int, int] = (1, 2)
items: set[tuple[int, str]] = {(1, "a"), (2, "b")}
litems: list[tuple[int, str]] = [(1, "a"), (2, "b")]
titems = ((1, "a"), (2, "b"))
one_key: dict[int, int] = {1: 1}
d1: dict[int, int] = {1: 2}
empty: dict[int, int] = {}
print("keys==set", d.keys() == s, s == d.keys())
print("keys==fset", d.keys() == fs, fs == d.keys())
print("keys!=set", d.keys() != {1}, {1} != d.keys())
print("keys==keys", d.keys() == e.keys(), d.keys() == f.keys(), d.keys() == g.keys())
print("keys==otherdict_keys", d.keys() == {1: 9, 2: 9}.keys())
print("keys==list", d.keys() == l, l == d.keys())
print("keys==tuple", d.keys() == t, t == d.keys())
print("keys==items", d.keys() == d.items(), d.items() == d.keys())
print("items==set", d.items() == items, items == d.items())
print("items==fset", d.items() == frozenset(items), frozenset(items) == d.items())
print("items==list", d.items() == litems, litems == d.items())
print("items==tuple", d.items() == titems, titems == d.items())
print("items==items", d.items() == e.items(), d.items() == f.items(), d.items() == g.items())
print("values==values", d.values() == d.values(), d.values() == e.values())
v = d.values()
print("values self", v == v, v != v)
vv = one_key.values()
kk = one_key.keys()
print("one values self", vv == vv, vv != vv)
print("one values vs keys", kk == vv, vv == kk)
print("values==keys", d.values() == d.keys(), d.keys() == d.values())
print("values==set", d.values() == {"a", "b"}, {"a", "b"} == d.values())  # type: ignore[comparison-overlap]
print("values==list", d.values() == ["a", "b"], ["a", "b"] == d.values())  # type: ignore[comparison-overlap]
print("values==tuple", d.values() == ("a", "b"), ("a", "b") == d.values())  # type: ignore[comparison-overlap]
print("values==items", d.values() == d.items(), d.items() == d.values())
print("cross empty", d1.keys() == {2: 3}.keys(), empty.keys() == set(), set() == empty.keys())
print("cross kinds empty", empty.keys() == empty.items(), empty.items() == empty.keys(),
      empty.keys() == empty.values(), empty.values() == empty.keys())
print("one cross", d1.keys() == d1.items(), d1.items() == d1.keys())
print("keys order", d.keys() == {2, 1}, {2, 1} == d.keys())
print("keys == none", d.keys() == None, None == d.keys())
print("items == list tuples", d.items() == [(1, "a"), (2, "b")])
