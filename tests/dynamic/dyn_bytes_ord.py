# ord() of a bytes or bytearray of length 1 (python3 prints the byte); the error texts for other lengths and types are CPython's
def t(f):
    try:
        print(f())
    except Exception as e:
        print(type(e).__name__ + ': ' + str(e))


print(ord(b'a'), ord(bytearray(b'\xff')), ord('é'), ord(b'\x00'))
t(lambda: ord(b''))
t(lambda: ord(b'ab'))
t(lambda: ord(bytearray(b'abc')))
t(lambda: ord(memoryview(b'a')))
vals = [5, 2.5, None, [1]]
t(lambda: ord(vals[0]))
t(lambda: ord(vals[1]))
t(lambda: ord(vals[2]))
t(lambda: ord(vals[3]))
t(lambda: ord('ab'))
xs = [b'z', 'y', bytearray(b'x')]
print([ord(x) for x in xs])
print(ord(xs[0]) + ord(xs[2]))
