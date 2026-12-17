# ord() of a length-1 bytes / bytearray, and CPython's TypeError texts for every other argument
def t(label, f):
    try:
        print(label, repr(f()))
    except Exception as e:
        print(label, type(e).__name__ + ': ' + str(e))


b1 = b'a'
b2 = b'ab'
b0 = b''
ba1 = bytearray(b'z')
ba2 = bytearray(b'xy')
ba0 = bytearray()
t('ord b1', lambda: ord(b1))
t('ord b2', lambda: ord(b2))
t('ord b0', lambda: ord(b0))
t('ord ba1', lambda: ord(ba1))
t('ord ba2', lambda: ord(ba2))
t('ord ba0', lambda: ord(ba0))
t('ord hi', lambda: ord(b'\xff'))
t('ord nul', lambda: ord(b'\x00'))
t('ord str', lambda: ord('a'))
t('ord str2', lambda: ord('ab'))
t('ord str0', lambda: ord(''))
t('ord int', lambda: ord(5))
t('ord mv', lambda: ord(memoryview(b'a')))
t('ord none', lambda: ord(None))
t('ord list', lambda: ord([1]))
print(ord(b'a'))
print(ord(bytearray(b'q')) + 1)
x = [b'a', 'b', bytearray(b'c')]
for v in x:
    print(ord(v))

