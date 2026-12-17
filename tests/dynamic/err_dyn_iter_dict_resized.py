# RuntimeError: dictionary changed size during iteration (reversed over a dict)
d = {"a": 1, "b": 2, "c": 3}
for k in reversed(d):
    print(k)
    d["z"] = 0
print("not reached")
