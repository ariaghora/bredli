# str slicing by code point with all start/stop/step combinations, ASCII, accents, CJK and emoji
s = "héllo wörld 日本語😀!"
print(len(s))
print(s[1:4], s[:5], s[6:], s[:], s[-3:], s[:-3], s[-6:-2])
print(s[::2], s[1::3], s[::-1], s[8:2:-2], s[-1:-5:-1])
print(s[5:2], s[100:], s[:100], s[-100:3], s[3:-100] == "", s[::100])
e = "日本語😀"
print(e[1:3], e[::-1], e[:2] + e[2:], e[-2:], e[1:], e[::2], e[3:0:-1])
i = 2
j = 7
print(s[i:j], s[j:i:-1], s[i:], s[:j], s[-j:-i])
print(s[2:10][1:4], s[::-1][::-1] == s)
print(len(s[2:9]), len(s[::3]), len(s[5:5]))
