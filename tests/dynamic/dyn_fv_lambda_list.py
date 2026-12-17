# lambdas stored in a list
fs = [lambda x: x + 1, lambda x: x * 2, lambda x: x - 3]
for f in fs:
    print(f(10))
print([f(1) for f in fs])
print(fs[1](fs[0](4)))
fs.append(lambda x: x * x)
print(len(fs), fs[3](9))
