# chained comparisons with in / not in: middle operands run once, a false link skips the rest
def tag(name: str, v: str) -> str:
    print('eval', name)
    return v


s: str = 'hello'
print('e' in s < 'z')
print('e' in s < 'a')
print('q' in s < 'z')
print('e' not in s < 'z')
print('q' not in s < 'z')
print('a' in 'abc' in 'xabcx')
print('a' in 'abc' in 'xyz')
print('z' in 'abc' in 'xabcx')
print('a' not in 'xyz' not in 'q')
print('a' in 'abc' not in 'xyz')
print('' in '' in '')
print('' in 'abc' in 'abc')
print('abc' in 'abc' == 'abc')
print('abc' in 'abc' != 'abc')
print('a' in 'abc' in 'xabcx' in 'qxabcxq')
print('a' in 'abc' in 'xyz' in tag('never', 'q'))
print('--- middle calls')
print(tag('L', 'b') in tag('M', 'abc') in tag('R', 'xabcx'))
print('--- false first link')
print(tag('L', 'z') in tag('M', 'abc') in tag('R', 'xabcx'))
print('--- false second link')
print(tag('L', 'b') in tag('M', 'abc') in tag('R', 'xyz'))
print('--- in then <')
print('e' in tag('M', s) < tag('R', 'z'))
print('q' in tag('M', s) < tag('R', 'z'))
print('--- not in then <')
print(tag('L', 'q') not in tag('M', s) < tag('R', 'z'))
print(tag('L', 'e') not in tag('M', s) < tag('R', 'z'))
if 'a' in 'abc' in 'xabcx':
    print('if taken')
if 'a' in 'abc' in 'xyz':
    print('if not taken')
else:
    print('else taken')
i: int = 0
w: str = ''
while 'q' not in w < 'xxxxx':
    w += 'x'
    i += 1
print(i, w)
flag: bool = 'a' in 'abc' in 'xabcx'
print(flag, not flag)
print(('a' in 'abc' in 'xabcx') or tag('skipped', 'x') in 'x')
print('a' in 'abc' in 'xabcx' and 'b' in 'abc' in 'abcd')
