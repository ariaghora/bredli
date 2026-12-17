# strings: scan a 400000-character string by index 20 times, counting three characters
s: str = 'x7ab' * 100000
sevens: int = 0
others: int = 0
for r in range(20):
    for k in range(len(s)):
        c: str = s[k]
        if c == '7':
            sevens += 1
        if c == 'a' or c == 'b':
            others += 1
print(len(s), sevens, others)
t: str = s[1000:1040]
print(t, t.upper(), len(t))
