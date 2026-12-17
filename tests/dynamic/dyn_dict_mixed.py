# dicts whose values have different types, no annotation: update in place, nested dicts and lists, views, deletion
d = {"i": 1, "s": "text", "f": 2.5, "n": None, "b": False, "l": [1, 2], "t": (1, 2), "d": {"x": 1}}
print(d)
for k in d:
    print(k, repr(d[k]), type(d[k]).__name__)
d["i"] += 10
d["s"] += "!"
d["l"].append(3)
d["d"]["y"] = 2
d["new"] = [d["i"], d["s"]]
print(d)
del d["f"]
del d["l"]
print(list(d.keys()))
print(list(d.values()))
print(list(d.items())[:2])
print(len(d), "i" in d, "f" in d, d["d"], d["t"][1])
for item in d.items():
    print(item[0], item[1])
total = 0
for k in d:
    if isinstance(d[k], int):
        total += d[k]
print(total)
