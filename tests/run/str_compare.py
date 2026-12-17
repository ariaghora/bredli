# string ==, !=, <, <=, >, >= including prefixes, empty string and case order
print('a' < 'b', 'b' < 'a', 'a' < 'a')
print('abc' < 'abd', 'abd' < 'abc')
print('abc' < 'ab', 'ab' < 'abc')
print('' < 'a', 'a' < '', '' < '')
print('Z' < 'a', 'a' < 'Z', 'A' < 'a')
print('a' <= 'a', 'a' <= 'b', 'b' <= 'a')
print('b' >= 'b', 'b' >= 'a', 'a' >= 'b')
print('b' > 'a', 'a' > 'b', 'a' > 'a')
abc: str = 'abc'
abd: str = 'abd'
sp: str = ' '
print('abc' == abc, 'abc' == abd, 'abc' != abc, 'abc' != 'ab' + '')
print('' == '', '' != '', '' == sp)
print('10' < '9', '10' < '2', '9' < '10')
print('apple' < 'apricot', 'apple' < 'apple pie')
print('a' < 'b' < 'c', 'a' < 'c' < 'b')
ca: str = 'a'
cb: str = 'b'
print('a' == ca == 'a', 'a' == ca != cb)
x: str = 'hello'
y: str = 'hello' + ''
z: str = 'hell' + 'o'
print(x == y, y == z, x < z, x <= z, x >= z)
print('0' < 'A' < 'a', ' ' < '!', '~' > '}')
