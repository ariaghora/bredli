# RuntimeError when a key is deleted during iteration over the dict
d: dict[str, int] = {"a": 1, "b": 2, "c": 3}
for k in d:
    print(k)
    del d[k]
print("unreachable")
