def t(f):
    try:
        print(f())
    except Exception as e:
        print(type(e).__name__ + ': ' + str(e))


class B:
    def __bytes__(self):
        return b'BB'


class C:
    def __bytes__(self):
        return 'no'


class D:
    pass


m = memoryview(b'abc')
ma = memoryview(bytearray(b'xyz'))
ms = memoryview(b'abcdef')[::2]
print(b'%s|%b|%r|%a' % (B(), B(), b'q', b'q'))
t(lambda: b'%s' % C())
t(lambda: b'%s' % D())
t(lambda: bytes(B()))
t(lambda: bytes(C()))
t(lambda: bytes(D()))
t(lambda: b'%s' % m)
t(lambda: b'%b' % ma)
t(lambda: b'%s' % ms)
t(lambda: b'%s %s' % (m, bytearray(b'q')))
t(lambda: b'%d' % m)
t(lambda: '%s' % (m.tobytes(),))
t(lambda: '{}'.format(m.tobytes()))
t(lambda: '{}'.format(ms.tobytes()))
t(lambda: '%s' % (str(m)[:9],))
t(lambda: f'{ms.tolist()}')
t(lambda: '{:>3}'.format(m[0]))
t(lambda: bytes(m) + bytes(ma))
t(lambda: format(m, 's'))
