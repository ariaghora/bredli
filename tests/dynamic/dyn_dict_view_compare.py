# dict view comparisons with tagged Value receivers (dicts reached through a mixed list)
rows = [{"a": 1, "b": 2}, {"b": 2, "a": 1}, {"a": 1, "c": 3}]
d = rows[0]
e = rows[1]
g = rows[2]
print("keys==set", d.keys() == {"a", "b"}, {"a", "b"} == d.keys())
print("keys==fset", d.keys() == frozenset({"a", "b"}), frozenset({"a", "b"}) == d.keys())
print("keys!=set", d.keys() != {"a"}, {"a"} != d.keys())
print("keys==keys", d.keys() == e.keys(), d.keys() == g.keys())
print("keys==list", d.keys() == ["a", "b"], ["a", "b"] == d.keys())
print("keys==tuple", d.keys() == ("a", "b"), ("a", "b") == d.keys())
print("items==set", d.items() == {("a", 1), ("b", 2)}, {("a", 1), ("b", 2)} == d.items())
print("items==fset", d.items() == frozenset({("a", 1), ("b", 2)}), frozenset({("a", 1), ("b", 2)}) == d.items())
print("items==items", d.items() == e.items(), d.items() == g.items())
print("items==list", d.items() == [("a", 1), ("b", 2)], [("a", 1), ("b", 2)] == d.items())
v = d.values()
w = d.values()
print("values==values", v == w, v == v, v != v)
print("values==set", v == {1, 2}, {1, 2} == v)
print("values==list", v == [1, 2], [1, 2] == v)
print("values==tuple", v == (1, 2), (1, 2) == v)
print("values==keys", v == d.keys(), d.keys() == v)
print("values==items", v == d.items(), d.items() == v)
empty = [{}, {}]
print("empty keys==items", empty[0].keys() == empty[1].keys(), empty[0].keys() == empty[1].items())
one = [{"a": 1}]
o = one[0]
ov = o.values()
ok = o.keys()
print("one values self", ov == ov, ov != ov)
print("one values vs keys", ok == ov, ov == ok)
print("keys==none", d.keys() == None, None == d.keys())
