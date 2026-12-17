# item 6 (tagged runtime value): plain beside
a: int = 7
b = a // 2
c = a / 2
s = 'k' * 3
mixed = [a, b, c, s]
print(a, b, c, s)
print(mixed)
t = 0
for i in range(10):
    t += i * a
print(t, t + 1, t / 4)
f = 0.5
f = f * 3
print(f, mixed[2], mixed[2] == c, mixed[0] == a)
