import sys
print(2**64 + (len(sys.argv) - 1))
print(bytes([1, 2]) + bytes(2), (2**70).to_bytes(10, 'big'), int.from_bytes(b'\x01' + b'\x00' * 9, 'big'))
print(b'abc'.decode().upper(), len('é'.encode()), [c for c in b'ab'], {c: 1 for c in b'ab'})
x = b'abc'
x += b'd'
print(x, x is x)
print(b'abc' != b'abd', b'abc' > b'ab', b'' < b'a', not b'', b'a' and b'b', b'' or b'c')
print('%s' % b'x', '%r' % b'x', f'{b"x"} {b"y"!r}', repr([b'a', bytearray(b'b'), memoryview(b'c').tobytes()]))
print(len(bytearray(5)), bytes(bytearray(b'ab')) == b'ab')
s = {b'apple', b'banana', b'cherry', b'date', b'elder', b'fig'}
print(sorted(s), len(s))
d = {b'k1': 1, b'k2': 2, bytearray(b'x').hex(): 3}
print(d)
print(b'abc' in {b'abc'}, bytearray(b'abc') == b'abc', b'abc' == bytearray(b'abc'))
t = (b'a', 1, b'b')
print(t, t == (b'a', 1, b'b'), t < (b'a', 2, b'a'))
fs = frozenset([b'a', b'b'])
print(len(fs), b'a' in fs)
print(list(reversed(b'abc')), list(enumerate(b'ab')), list(zip(b'ab', b'cd')))
print(min(b'cab'), sorted(b'cab'), any(b'\x00'), all(b'ab'))
print(b'a,b,c'.split(b','), b' x '.strip(), b'abc'.startswith(b'ab'), b'abc'.find(b'c'), b'abcabc'.count(b'bc'))
