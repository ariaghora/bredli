# __bytes__ of a program class: bytes(obj), %s / %b of bytes formatting, and the TypeError texts
class Good:
    def __bytes__(self) -> bytes:
        return b'good'


class Bad:
    def __bytes__(self):
        return 'text'


class BadInt:
    def __bytes__(self):
        return 5


class BadBA:
    def __bytes__(self):
        return bytearray(b'ba')


class Both:
    def __bytes__(self):
        return b'wins'

    def __len__(self):
        return 3


class Idx:
    def __index__(self):
        return 4


class Plain:
    pass


class Boom:
    def __bytes__(self):
        raise ValueError('boom')


class Empty:
    def __bytes__(self):
        return b''


def t(label, f):
    try:
        print(label, repr(f()))
    except Exception as e:
        print(label, type(e).__name__ + ': ' + str(e))


t('bytes Good', lambda: bytes(Good()))
t('bytes Bad', lambda: bytes(Bad()))
t('bytes BadInt', lambda: bytes(BadInt()))
t('bytes BadBA', lambda: bytes(BadBA()))
t('bytes Both', lambda: bytes(Both()))
t('bytes Idx', lambda: bytes(Idx()))
t('bytes Plain', lambda: bytes(Plain()))
t('bytes Boom', lambda: bytes(Boom()))
t('bytes Empty', lambda: bytes(Empty()))
t('bytearray Good', lambda: bytearray(Good()))
t('bytearray Idx', lambda: bytearray(Idx()))
t('%s Good', lambda: b'<%s>' % Good())
t('%b Good', lambda: b'<%b>' % Good())
t('%s Bad', lambda: b'<%s>' % Bad())
t('%b BadInt', lambda: b'<%b>' % BadInt())
t('%s BadBA', lambda: b'<%s>' % BadBA())
t('%s Plain', lambda: b'<%s>' % Plain())
t('%s Idx', lambda: b'<%s>' % Idx())
t('%s str', lambda: b'<%s>' % 'x')
t('%s int', lambda: b'<%s>' % 5)
t('%s Boom', lambda: b'<%s>' % Boom())
t('%s tuple', lambda: b'<%s %b>' % (Good(), Empty()))
t('%5s Good', lambda: b'<%5s>' % Good())
t('%-6s Good', lambda: b'<%-6s>' % Good())
t('%.2s Good', lambda: b'<%.2s>' % Good())
t('bytes lst', lambda: bytes([Good()]))
t('join', lambda: b','.join([Good()]))
t('bytes+', lambda: b'a' + Good())
t('bytearray +', lambda: bytearray(b'a') + Good())
g = Good()
print(bytes(g), b'%s' % g, len(bytes(g)))
objs = [Good(), b'raw', bytearray(b'ba'), memoryview(b'mv')]
for o in objs:
    print(b'[%s]' % o)
print(b'%s-%s' % (Good(), b'z'))
