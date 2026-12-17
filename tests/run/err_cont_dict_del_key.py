# KeyError on del d[k] of a missing key
d: dict[str, int] = {"a": 1, "b": 2}
del d["a"]
print(d)
k = "a"
del d[k]
print("unreachable")
