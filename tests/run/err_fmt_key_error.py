# KeyError: 'b' (a missing mapping key)
d: dict[str, int] = {"a": 1}
print("%(a)d" % d)
print("%(b)d" % d)
print("unreachable")
