# expect-error: a dict view
d = {"a": 1, "b": 2}
e = {"b": 5, "z": 6}
def get_keys():
    return d.keys()
print(get_keys() | e.keys())
