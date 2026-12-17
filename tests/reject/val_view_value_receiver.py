# expect-error: a dict view
d = {"a": 1, "b": 2}
e = {"b": 5, "z": 6}
rows = [d, e]
r = rows[0]
print(r.keys() | e.keys())
