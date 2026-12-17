# an unannotated function called in loops where the loop variable has different types
def sq(x):
    return x * x


out = []
for i in range(4):
    out.append(sq(i))
print(out)
for f in [0.5, 1.5]:
    print(sq(f))
for s in "ab":
    print(sq(s) if False else s)
for v in [1, 2.5, True]:
    print(sq(v))
print([sq(k) for k in range(5)], [sq(k) for k in [1.5, 2.5]])
