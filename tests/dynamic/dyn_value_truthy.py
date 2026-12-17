# truthiness of values of every type; not, or, and and bool() on values of unknown type
vals = [0, 1, 0.0, 2.5, "", "x", [], [0], (), (0,), {}, {"a": 1}, None, True, False]
for v in vals:
    if v:
        print("T", repr(v))
    else:
        print("F", repr(v))
print([bool(v) for v in vals])
print([not v for v in vals][:5])
print([v or "default" for v in vals][:6], [v and "yes" for v in vals][6:10])
x = vals[0] or vals[5]
y = vals[4] and vals[1]
print(x, y, vals[7] or 0, vals[8] or 0, vals[1] and vals[3])
