# TypeError: <lambda>() missing 1 required keyword-only argument: 'b'
h = lambda a, *, b: a
print("before")
print(h(1))
