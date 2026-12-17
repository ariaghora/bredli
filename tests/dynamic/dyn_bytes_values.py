def g(x):
    if isinstance(x, (str, bytes)):
        return 'text-like'
    if isinstance(x, bytearray):
        return 'ba'
    return 'other'


print(g('a'), g(b'a'), g(bytearray()), g(1), g(memoryview(b'x')))
print(type(b'a').__name__, type(bytearray()).__name__, type(memoryview(b'a')).__name__, type(b'a'), type(bytearray()), type(memoryview(b'')))
print(str(b'abc', 'utf-8'), str(b'\xff', 'utf-8', 'replace'), str(b'ab'))
print(bytes(b'abc'), bytes(bytearray(b'q')), bytes(list(range(4))), bytes(2) + b'z', bytearray(2), bytearray('hi', 'ascii'))
print('abc'.encode('ascii'), 'abc'.encode(encoding='utf-8'), 'é'.encode('latin-1'), 'é'.encode('utf-8', 'strict'))
print('é'.encode('ascii', 'replace'), 'é'.encode('ascii', 'ignore'), 'é'.encode('ascii', 'backslashreplace'), 'é'.encode('ascii', 'xmlcharrefreplace'))
print(b'\xc3\xa9'.decode(), b'\xe9'.decode('latin-1'), b'ab\xff'.decode('ascii', 'ignore'), b'ab\xff'.decode('utf-8', 'backslashreplace'))
