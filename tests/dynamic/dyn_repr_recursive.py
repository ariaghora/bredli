# repr of recursive containers prints [...] and {...}; shared (non recursive) references print in full
a = [1, 2]
a.append(a)
print(a)
print(len(a), a[2][2][0])
d = {"k": 1}
d["self"] = d
print(d)
t = [None]
t[0] = t
print(t, [t])
x = [1]
y = [x, x]
print(y)
z = [x, [x]]
print(z, repr(z), str(y))
