# expect-error: a dict view
d = {"a": 1, "b": 2}
e = {"b": 5, "z": 6}
print(d.items() ^ e.items())
