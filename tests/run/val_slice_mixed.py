# item 6 (tagged runtime value): slice mixed
xs = [1, 'a', 2.5, None, [1], True, (2,)]
print(xs[1:3], xs[-2:], xs[:2], xs[::2], xs[::-1], xs[5:1:-2], xs[10:], xs[-100:2])
t = (1, 'b', None, 3.5)
print(t[1:], t[::-1], t[1:3])
s = 'héllo wörld'
print(s[1:4], s[::-1], s[-3:])
