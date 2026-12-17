# Dict stores: value, key, setdefault and update all warn and widen.
# warning: 7: d is declared dict[str, int] at line 6, but str is stored here [-Wannotation]
# warning: 9: d is declared dict[str, int] at line 6, but int is used as a key here [-Wannotation]
# warning: 11: d is declared dict[str, int] at line 6, but str is stored here [-Wannotation]
# warning: 13: d is declared dict[str, int] at line 6, but str is stored here [-Wannotation]
d: dict[str, int] = {"a": 1}
d["b"] = "v"
print(d)
d[2] = 3
print(d)
d.setdefault("c", "s")
print(d)
d.update({"e": "u"})
print(d)
print(d[2], d.get("b"), d.pop("b"))
