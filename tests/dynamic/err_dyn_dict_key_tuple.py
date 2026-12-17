# KeyError: (1, 'a') shows the repr of a tuple key
d = {(1, "b"): 1}
print(d[(1, "b")])
k = (1, "a")
print(d[k])
