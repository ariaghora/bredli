# bytes basics: literals, encoding of str, and comparison with str.
s = 'héllo €'
a = b'abc\x00\xff'
r = rb'a\nb'
print(a, r, len(a), len(r))
print(a[0], a[-1], a[1:3], a[::-1], a[::2])
for x in b'hi!':
    print(x)
print(b'ab' + b'cd', b'ab' * 3, 2 * b'xy', b'' == b'', b'a' < b'b', b'ab' <= b'a')
print(98 in b'abc', b'bc' in b'abc', b'z' in b'abc')
e = s.encode()
print(e, len(e), e.decode() == s)
print(s.encode('utf-8') == e, e.decode('utf-8'))
print(b'\xff\xfe'.decode('utf-8', 'replace'), b'\xff'.decode('latin-1'))
print(bytes([65, 66, 67]), bytes(3), bytearray(b'xyz'), bytes('é', 'utf-8'))
print(isinstance(a, bytes), isinstance(a, (str, bytes)), isinstance('a', (str, bytes, bytearray)), isinstance(bytearray(), bytearray))
print(b'abc'.hex(), bytes.fromhex('00ff10'))
print((258).to_bytes(2, 'big'), int.from_bytes(b'\x01\x02', 'little'))
print(b'a\'b', b"a'b\"", b'\t\r\n\\', repr(b'\x7f\x80'), str(b'x'))
print({b'a': 1, b'b': 2}[b'b'], {b'a', b'a', b'b'} == {b'b', b'a'})
b = bytearray(b'abc')
b.append(100)
b[0] = 65
b.extend(b'ef')
print(b, len(b), bytes(b), b == b'Abcdef', b'Abcdef' == b)
m = memoryview(b'hello')
print(m[1], len(m), m.tobytes(), bytes(m[1:3]))
print(sorted([b'b', b'a', b'ab']), max(b'abc'), list(b'ab'), tuple(b'ab'), sum(b'ab'))
print(bool(b''), bool(b'a'))
