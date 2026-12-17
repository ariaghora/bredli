# expect-error: a dict view
d = {"a": 1, "b": 2}
x = d.keys() if len(d) > 1 else []
print(x)
