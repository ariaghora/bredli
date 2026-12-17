# dict views keys(), values(), items(): iteration in insertion order, len, in, list(), sum
d: dict[str, int] = {"x": 1, "y": 2, "z": 3}
for k in d.keys():
    print(k)
for v in d.values():
    print(v)
for item in d.items():
    print(item, item[0], item[1])
print(len(d.keys()), len(d.values()), len(d.items()))
print(list(d.keys()), list(d.values()), list(d.items()))
print("x" in d.keys(), "q" in d.keys(), 2 in d.values(), 9 in d.values(), ("y", 2) in d.items(), ("y", 3) in d.items())
total = 0
for v in d.values():
    total += v
print(total, sum(d.values()))
d["w"] = 0
print(list(d.keys()))
for k in d:
    d[k] = d[k] * 2
print(d)
for item in d.items():
    print(item[0] * 2, item[1] + 1)
