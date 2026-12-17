# len of literals, variables, concatenations and repetitions
print(len(''))
print(len('a'))
print(len('hello world'))
print(len(' '))
s: str = 'abc'
print(len(s), len(s + s), len(s * 5), len(s * 0))
print(len(str(12345)), len(str(-12345)), len(str(0)))
print(len(str(True)), len(str(False)), len(str(None)))
print(len(str(1.5)), len(str(100.0)))
print(len('a' + 'bc' + 'def'))
n: int = len('four') * len('three')
print(n)
print(len('abc') == 3, len('') == 0, len('ab') < len('abc'))
print(len('\t'), len('\n'), len('\\'), len('\''), len('\"'))
print(len('\x41\x42'), len('\101'), len('\a\b\f\v\r'))
total: int = 0
w: str = ''
for i in range(10):
    w += 'ab'
    total += len(w)
print(w, total)
