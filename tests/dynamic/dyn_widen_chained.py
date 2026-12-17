# chained assignment and widening: a = b = value gives both variables the value; later they diverge in type
a = b = 5
print(a, b)
a = "s"
print(a, b, type(a).__name__, type(b).__name__)
b = [a, b]
print(a, b)
x = y = []
x.append(1)
print(x, y)
y = None
print(x, y)
c = d = e = 1.5
d = 2
e = "e"
print(c, d, e)
