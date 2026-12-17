# strings containing an embedded NUL character: len, print, comparison
print(len('a\0b'))
print(len('\0'))
print(len('\0\0\0'))
print('a\0b')
short: str = 'a'
other: str = 'a\0c'
print('a\0b' == 'a\0b', 'a\0b' == short, 'a\0b' == other)
print('a\0b' < 'a\0c', 'a\0b' > 'a', 'a' < 'a\0')
print('a' + '\0' + 'b' == 'a\0b')
print(len('a\0b' * 3), len('a\0b' + 'c'))
print('\0' < '\x01', '' < '\0')
print('x\0y', 'z', sep='\0')
s: str = 'ab\0cd'
print(len(s), s == 'ab\0cd', s > 'ab')
