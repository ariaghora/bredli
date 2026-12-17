# dict keys of different types without annotation: True replaces key 1, 1.5, None, tuples; insertion order
d = {1: "a", "1": "b", 1.5: "c", None: "d", (1, 2): "e", True: "f", 2: "g", 2.0: "h"}
print(d)
print(len(d), d[1], d[1.0], d[True], d[(1, 2)], d[None], d[2], d[1.5])
for k in d:
    print(repr(k), type(k).__name__, d[k])
d[(3, (4, None))] = [1]
d[(3, (4, None))].append(2)
print(d[(3, (4, None))], (3, (4, None)) in d, (3, (4, 0)) in d)
keys = list(d.keys())
print(keys)
for i in range(len(keys)):
    if i % 2 == 0:
        del d[keys[i]]
print(d)
