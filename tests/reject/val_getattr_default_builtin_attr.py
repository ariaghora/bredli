# expect-error: of the builtin attribute 'real' is not supported
v = [1, "a"]
print(getattr(v[0], "real", 9))
