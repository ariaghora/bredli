# string concatenation chains, empty strings, len of results
a: str = 'foo'
b: str = 'bar'
print(a + b)
print(a + ' ' + b + '!')
print(a + '' + b)
print('' + '')
print(len('' + ''))
c: str = a + b + a + b
print(c, len(c))
s: str = ''
s = s + 'x'
s = s + s
s = s + s
print(s, len(s))
print('1' + '2' + '3')
print(len(a + b), len(a) + len(b))
print(a + b == 'foobar', a + b != 'foobar')
print('a' + 'b' == 'ab')
print(len('abc' + 'defgh' + ''))
print('[' + a + ']', '[' + '' + ']')
