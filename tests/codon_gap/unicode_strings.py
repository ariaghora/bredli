# codon_gap: strings are full Unicode: len, indexing, slicing, printing, concat, comparison
s = 'héllo wörld ✓ 日本語 😀'
print(s)
print(len(s))
print(s[1], s[-1], s[12], s[14])
print(s[0:5], s[6:11], s[-3:])
print(len('日本語'), len('😀'), len('é'))
print('é' + 'a', 'a' < 'é', 'é' < '日')
print(ord('é'), ord('😀'), chr(233), chr(0x65e5))
for ch in 'é日':
    print(ch)
print(s.upper())
