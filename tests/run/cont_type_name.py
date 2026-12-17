# type(x).__name__ and isinstance for scalars and containers; bool counts as int
a = 1
b = 2.5
c = "s"
d = True
e = None
f = [1]
g = {"k": 1}
h = (1, 2)
print(type(a).__name__, type(b).__name__, type(c).__name__, type(d).__name__, type(e).__name__, type(f).__name__, type(g).__name__, type(h).__name__)
print(isinstance(a, int), isinstance(a, float), isinstance(a, str), isinstance(a, bool), isinstance(a, list))
print(isinstance(d, int), isinstance(d, bool), isinstance(b, float), isinstance(b, int), isinstance(c, str))
print(isinstance(f, list), isinstance(g, dict), isinstance(h, tuple), isinstance(f, tuple), isinstance(h, list))
print(isinstance(a, (int, str)), isinstance(c, (int, float)), isinstance(h, (list, tuple, dict)), isinstance(e, (int, str)))
items = [1, "x", 2.5, True, None, [1], {"a": 1}, (1,), -7, ""]
for it in items:
    print(type(it).__name__, isinstance(it, int), isinstance(it, str), isinstance(it, (list, tuple)), isinstance(it, bool))
print(type(items[0]).__name__ == "int", type(len(items)).__name__)
print(type(type(a).__name__).__name__)
