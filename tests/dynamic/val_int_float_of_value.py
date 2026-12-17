# int() and float() of a Value (a list element, a lambda or function parameter) convert through the value's class at run time
vs = [4, "7", 2.5, True, " 12 ", "abc", None]


def f(x):
    return int(x), float(x)


print(f(vs[0]), f(vs[1]), f(vs[2]), f(vs[3]), f(vs[4]))
print(int(vs[1]), float(vs[1]), int(vs[2]))
try:
    f(vs[5])
except ValueError as e:
    print(e)
try:
    f(vs[6])
except TypeError as e:
    print(e)
