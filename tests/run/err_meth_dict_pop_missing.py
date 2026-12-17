# KeyError: 'k' (dict.pop without a default on a typed dict)
d: dict[str, int] = {"a": 1}
print(d.pop("a"), d.pop("b", 0), d)
print(d.pop("k"))
