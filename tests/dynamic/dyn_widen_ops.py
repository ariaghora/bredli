# operations between assignments of a widening variable: +=, *=, concatenation, repetition, indexing, slicing
x = 1
x += 1
x *= 5
print(x)
x = "s"
x += "t"
x *= 2
print(x, x[1], x[1:3], len(x))
x = [1]
x += [2]
x *= 2
x[0] = "first"
print(x, x[0], x[-1], x[1:3])
x = (1, 2)
x += (3,)
x *= 2
print(x, x[0], x[1:3])
x = 2.5
x *= 2
x -= 1
x /= 2
print(x)
x = {"a": 1}
x["b"] = 2
x["a"] += 10
print(x, len(x))
y = 5
for _ in range(3):
    y = y * 2
y = str(y) + "!"
y = y * 2
print(y)
z = []
z.append(1)
z = z + ["a"]
z.append(z[0])
print(z)
