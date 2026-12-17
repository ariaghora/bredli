def t(f):
    try:
        print(f())
    except Exception as e:
        print(type(e).__name__ + ': ' + str(e))


t(lambda: b'abc'[3])
t(lambda: b'abc'[1.5])
t(lambda: b'abc' + 'x')
t(lambda: 'x' + b'abc')
t(lambda: b'abc' * 'x')
t(lambda: b'abc' < 'x')
t(lambda: b'\xff'.decode())
t(lambda: bytes([256]))
t(lambda: bytes([-1]))
t(lambda: bytes(['a']))
t(lambda: 'a' in b'abc')
t(lambda: 300 in b'abc')
t(lambda: bytes(-1))
t(lambda: (256).to_bytes(1, 'big'))
t(lambda: (-1).to_bytes(1, 'big'))
t(lambda: bytes.fromhex('zz'))
t(lambda: b'abc'.decode('nope'))
t(lambda: 'abc'.encode('nope'))
t(lambda: len(b'abc'))
t(lambda: bytearray(b'abc')[5])
t(lambda: b'abc'[::0])
t(lambda: 'é'.encode('ascii'))
