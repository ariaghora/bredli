# expect-error: a dict view
d = {"a": 1, "b": 2}
e = {"b": 5, "z": 6}
xs = [d.keys(), e.keys()]
print(xs[0] | xs[1])
