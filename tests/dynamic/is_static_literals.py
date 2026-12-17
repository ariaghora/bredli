# `x is <literal>` with a static int, str or tuple: True exactly when x equals a literal that CPython always caches (an int from -5 to 1024, '' or ())
a = 3 + 2
b = int("5")
c = len("xyz") * 100 + 24
s = "ab"[1:]
e = "ab"[2:]
t = tuple([])
big = 5 * 1000
print(a is 5, b is 5, c is 1024, b is not 5, 5 is a, e is "", t is (), s is "", big is 1024, a is -5)
print(a is a, s is s, a is not a)
