# one unannotated module-level variable holds an int, a str, a float, a list, None, a tuple, a dict and a bool in turn
x = 1
x = x + 41
print(x, type(x).__name__, x * 2)
x = "hello"
x = x + " world"
print(x, type(x).__name__, len(x), x.upper())
x = 2.5
x = x * 2
print(x, type(x).__name__, x / 4)
x = [1, 2]
x.append(3)
x = x + [4]
print(x, type(x).__name__, len(x), x[-1])
x = None
print(x, type(x).__name__, x is None, x == None)
x = (1, "t")
print(x, type(x).__name__, x[1])
x = {"k": [1]}
x["k"].append(2)
print(x, type(x).__name__)
x = True
print(x, type(x).__name__, x + 1)
x = 7
print(x, type(x).__name__, x % 4)
y = 0
y = "zero"
y = y * 2
print(y, type(y).__name__)
y = len(y)
print(y, type(y).__name__)
