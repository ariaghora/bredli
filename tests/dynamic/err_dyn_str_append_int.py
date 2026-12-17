# a long Value string appended in place, then a TypeError when an int is appended: stdout before the error is exact
vals = [1, "seed"]
s = vals[1]
for i in range(400):
    s += "ab"
t = s
print(len(s), s[-3:])
s += 5
print("unreachable", len(t))
