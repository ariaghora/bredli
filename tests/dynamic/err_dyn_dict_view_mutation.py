# a dict changing size while a view of it is iterated: RuntimeError, like CPython
d = {"a": 1, "b": 2}
for k in d.keys():
    print(k)
    d["c" + k] = 1
