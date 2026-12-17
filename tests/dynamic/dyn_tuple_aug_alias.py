# tuple += makes a new tuple, so an alias keeps the old value; list += changes the shared list in place
t = (1, 2)
u = t
t += (3,)
print(t, u)
t *= 2
print(t, u)
l = [1]
m = l
l += [2]
print(l, m)
l = l + [3]
print(l, m)
s = "ab"
r = s
s += "c"
print(s, r)
x = [t, l]
x[0] += (9,)
x[1] += [9]
print(x, t, l, m)
