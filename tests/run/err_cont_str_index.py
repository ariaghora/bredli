# IndexError: string index out of range (the length counts code points, not bytes)
s = "日本😀"
print(len(s), s[2], s[-3])
i = 3
print(s[i])
