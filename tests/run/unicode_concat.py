# concatenation and repetition of non-ASCII strings, and len of the results
a: str = 'é'
b: str = '日本'
c: str = '😀'
print(a + b + c, len(a + b + c))
print(a * 3, len(a * 3), 3 * b, len(3 * b))
print(c * 4, len(c * 4))
print(len(c * 0), len(a * -2))
print('[' + a * 0 + ']', '[' + b * 1 + ']')
s: str = ''
for i in range(4):
    s += '日'
    s += str(i)
    s += '€'
print(s, len(s))
r: str = 'é' * 1000
print(len(r), len(r + r), len(r * 3))
u: str = ''
for i in range(3):
    u = '😀' + u + 'é'
print(u, len(u))
