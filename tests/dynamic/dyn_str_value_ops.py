# str operations on elements of a mixed list: index, slice, upper, lower, ord, in, comparison
xs = ["héllo", 5, "WÖRLD", [1], "日本語"]
for i in range(len(xs)):
    if isinstance(xs[i], str):
        s = xs[i]
        print(i, s, s.upper(), s.lower(), len(s), s[0], s[-1], s[1:3], s[::-1], ord(s[0]), s[0] in s)
    else:
        print(i, "not a str", xs[i])
print(xs[0] < xs[2], xs[0] + xs[2], xs[0] * 2, chr(ord(xs[0][0]) + 1))
