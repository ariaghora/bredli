# TypeError: 'str' object cannot be interpreted as an integer
def f(a, s):
    out = []
    for p in enumerate(a, s):
        out.append(p)
    return out


print(f([1], 3))
print(f([1], "x"))
