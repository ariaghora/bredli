# ** with a Value operand (list/dict elements): accepted whenever no complex result is possible
vals = [-8, 3, 2.0, 0.5, True, -2.5, 0, 4]
print(vals[0] ** 2, vals[0] ** -1, vals[0] ** 3, vals[5] ** 2, vals[5] ** 3.0, vals[0] ** 2.0, vals[0] ** -2)
print(2 ** vals[1], 2 ** vals[3], 2.5 ** vals[3], 0 ** vals[1], 0.0 ** vals[1], 3 ** vals[0], 2 ** vals[5])
neg_int = -9
neg_float = -2.5
print(abs(neg_int) ** vals[3], abs(neg_float) ** vals[3], len(vals) ** vals[3], abs(neg_int) ** vals[0], len(vals) ** vals[7])
n = 3
flag = True
print(vals[0] ** n, vals[5] ** flag, vals[0] ** len(vals), vals[3] ** n)
for k in range(4):
    print(vals[0] ** k, vals[5] ** k, vals[2] ** k, vals[4] ** k)
y = vals[0]
y **= 2
print(y)
d = {"a": -3, "b": 2.0}
print(d["a"] ** 3, d["a"] ** 2.0, 2 ** d["b"], 2 ** d["a"], abs(neg_int) ** d["b"])
print([x ** 2 for x in vals], [len(vals) ** x for x in vals])
