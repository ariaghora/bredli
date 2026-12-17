# bytes and bytearray methods and in-place concatenation.
b = bytearray(b'hello')
b += b'!'
print(b, len(b))
b.insert(0, 33)
b.reverse()
print(b, b.pop(), b.pop(0), b)
del b[0]
print(b)
b.clear()
print(b, bool(b))
m = memoryview(bytearray(b'abcd'))
m[0] = 90
print(m.tobytes(), m.tolist(), m[1:3].tobytes())
print(m == memoryview(b'Zbcd'), len(m), list(m))
c = bytearray(b'abc')
d = c
d.append(100)
print(c)
print(int.from_bytes(b'\xff\xff', 'big', signed=True), (1024).to_bytes(3, byteorder='little'), (-2).to_bytes(2, 'big', signed=True))
print(b'ab'.hex(), b'abc'.hex('-'), bytes.fromhex('de ad'), bytearray.fromhex('01'))
print(b'a' * 0, b'abc'[5:], b'abc'[-2:], b'abc'[:-1], b'abcdef'[1:5:2], b'abcdef'[::-2])
