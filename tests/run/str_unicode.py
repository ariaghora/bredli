# the only non-ASCII file: len, print, compare and concat of non-ASCII strings
print(len('é'))
print(len('日本'))
print(len('日本語'))
print(len('aé日'))
print('é')
print('日本', 'é', sep=' / ')
plain_e: str = 'e'
print('é' == 'é', 'é' != plain_e, 'é' == '\xe9')
print(len('\xe9'), '\xe9')
print('é' + 'é', len('é' + 'é'))
print('é' * 3, len('é' * 3))
print('e' < 'é', 'é' < 'f', 'é' > 'z')
print('日' < '本', '日' > 'a', '日本' < '日本語')
print('naïve café', len('naïve café'))
s: str = ''
for i in range(3):
    s += 'é'
print(s, len(s))
print('ü' > 'u', 'ß' < 'z')
