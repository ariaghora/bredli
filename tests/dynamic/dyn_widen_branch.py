# the type of a variable depends on a run-time condition (if/else, conditional expression, nested branches)
n = len("abcd") + 3
if n % 2 == 0:
    v = n
else:
    v = "odd:" + str(n)
print(v, type(v).__name__)
w = n if n > 100 else "small"
print(w, type(w).__name__)
k = 1 if n else None
print(k, type(k).__name__)
for i in range(4):
    if i == 0:
        u = None
    elif i == 1:
        u = [i]
    elif i == 2:
        u = "two"
    else:
        u = 3.5
    print(i, u, type(u).__name__)
if n > 100:
    z = 1
elif n > 5:
    z = "mid"
else:
    z = [0]
print(z, type(z).__name__)
t = n > 5 and "big" or 0
print(t, type(t).__name__)
s = n < 5 and "big" or 0
print(s, type(s).__name__)
