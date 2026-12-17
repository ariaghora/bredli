# the builtin format(value, spec) on typed values (the same engine as the f-string fields)
i: int = 255
f: float = 0.1
s: str = "ab"
t: bool = False
print(format(i), format(f), format(s), format(t), format(None), format([1, 2]), format((1, 2)), format({1: 2}))
print(format(i, ""), format(f, ""), format(s, ""), format(t, ""))
print(format(i, "#06x"), format(i, "b"), format(f, ".3f"), format(f, "e"), format(f, ".20g"), format(s, ">5"), format(t, "d"))
spec: str = "*^9"
print(format(s, spec), format(i, spec), format(f, spec), format(t, spec))
print(format(1e300, ".2e"), format(5e-324), format(2.5, "%"), format(1234567, ","))
print(format(i, "=8d"), format(-i, "=8d"), format(-i, "0=8d"), format(f, "=10.2f"))
