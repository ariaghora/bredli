# KeyError with an int key (1.0 finds key 1, 2 does not exist)
d: dict[int, str] = {1: "one"}
print(d[1], d[True])
k = 2
d[k + 0]
print("unreachable")
