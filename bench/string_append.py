# strings: build one long string with += and str(), 200000 appends, then print its length
s: str = ''
for i in range(200000):
    s += str(i % 97)
    if i % 7 == 0:
        s += 'ab'
print(len(s))
print(s[1000:1040], len(s[1000:1040]))
