# str indexing by code point: ASCII, accented letters, CJK, emoji, combining marks, negative indices
s = "héllo wörld"
print(len(s), s[0], s[1], s[-1], s[-5], s[4])
cjk = "日本語テキスト"
print(len(cjk), cjk[0], cjk[2], cjk[-1], cjk[3])
emoji = "a😀b🎉c"
print(len(emoji), emoji[1], emoji[3], emoji[-1], emoji[2])
comb = "éx"
print(len(comb), comb[0] == "e", comb[1] == "́", comb[2])
for i in range(len(cjk)):
    print(i, cjk[i], ord(cjk[i]))
r = ""
for i in range(len(s)):
    r = s[i] + r
print(r)
print(s[1] + s[1] + s[-2], s[0] == "h", s[0] < s[1])
print(len(s[1]), len(emoji[1]), s[1] in s, emoji[1] in emoji)
