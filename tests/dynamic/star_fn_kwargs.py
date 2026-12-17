def f(**opts):
    return sorted(opts.items())


print(f())
print(f(a=1, b="x"))
d = {"k": 1, "j": 2}
print(f(**d))
print(f(z=0, **d))
print(f(**d, z=0))
print(f(**{"a": 1}, **{"b": 2}))
