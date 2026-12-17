# lambdas stored in a dict, called by key
ops = {"add": lambda a, b: a + b, "mul": lambda a, b: a * b, "sub": lambda a, b: a - b}
for name in ops:
    print(name, ops[name](6, 3))
print(ops["add"](1.5, 2), ops["mul"]("ab", 2))
ops["sub"] = ops["add"]
print(ops["sub"](6, 3))
