# KeyError on reading a missing key
d: dict[str, int] = {"a": 1}
print(d["a"])
k = "b"
print(d[k])
print("unreachable")
