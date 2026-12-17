# a str unpacks into its characters (mypy rejects this, so it lives here)
h, *mid, t = "abcde"
print(h, mid, t)
s1, s2 = "xy"
print(s1, s2)
*sa, sb = "xyz"
print(sa, sb)
for p, q in ["ab", "cd"]:
    print(p + q)
print([q + p for p, q in ["ab", "cd"]])
