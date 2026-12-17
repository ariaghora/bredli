# expect-error: a dict view can only be assigned
d = {"a": 1, "b": 2}
ks = d.keys()
ks = [1]
print(ks)
