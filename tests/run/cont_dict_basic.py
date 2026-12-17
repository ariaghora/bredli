# dict: literals, get and set, updating an existing key, in, len, del, truthiness
d: dict[str, int] = {"a": 1, "b": 2}
print(d, len(d))
d["c"] = 3
d["a"] = 10
d["b"] += 5
print(d, d["a"], d["b"], d["c"])
print("a" in d, "z" in d, "z" not in d, "a" not in d)
del d["a"]
print(d, len(d))
d["a"] = 7
print(d)
empty: dict[str, int] = {}
print(empty, len(empty), "x" in empty)
if d:
    print("truthy")
if not empty:
    print("falsy")
key = "b"
print(d[key], d["c"] + d[key])
counts: dict[int, int] = {}
for i in range(10):
    k = i % 3
    if k in counts:
        counts[k] += 1
    else:
        counts[k] = 1
print(counts)
nested: dict[str, dict[str, int]] = {"outer": {"inner": 1}}
nested["outer"]["inner"] += 1
nested["outer"]["other"] = 5
print(nested)
