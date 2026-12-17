# expect-error: a dict view
d = {"a": 1, "b": 2}
e = {"b": 5, "z": 6}
def union(ks):
    return ks | e.keys()
print(union(d.keys()))
