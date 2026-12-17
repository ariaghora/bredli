# expect-error: a dict view
d = {"a": 1, "b": 2}
holder = {"view": d.items()}
print(len(holder))
