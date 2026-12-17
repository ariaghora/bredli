# memoryview slices with a step: they share the source's bytes through a stride (CPython 3.15.3 output)
def t(f):
    try:
        print(f())
    except Exception as e:
        print(type(e).__name__ + ': ' + str(e))


m = memoryview(b'abcdef')
s = m[::2]
print(len(s), s.tobytes(), s.tolist(), list(s), bytes(s), s[1], s[-1], s[1:].tobytes(), s[::-1].tobytes())
print(s.readonly, s.contiguous, s.c_contiguous, s.f_contiguous, s.strides, s.shape, s.nbytes, s == b'ace', b'ace' == s, s.hex(), hash(s) == hash(b'ace'))
print(sorted(s), sum(s), max(s), 99 in s, 98 in s)
t(lambda: b'x' + s)
t(lambda: str(s, 'ascii'))
t(lambda: b''.join([s]))
t(lambda: bytearray(b'q') + s)
t(lambda: s.tobytes().decode())
t(lambda: b'ace'.startswith(s))
t(lambda: int.from_bytes(s, 'big'))
t(lambda: bytes(s[::-1]))
t(lambda: s[10])
t(lambda: s[::0])
t(lambda: s[1.5])
t(lambda: s['a'])
t(lambda: m[5:][::2].contiguous)
t(lambda: m[1:2][::2].contiguous)
t(lambda: memoryview(b'')[::2].contiguous)
t(lambda: m[::1].contiguous)
t(lambda: m[::-1].contiguous)
t(lambda: m[2:3][::-1].contiguous)
t(lambda: m[::-1].strides)
t(lambda: m[::3][::2].tobytes())
t(lambda: m[::3][::2].strides)
t(lambda: m[::-2][::-1].tobytes())
t(lambda: m[10:][::2].tobytes())
t(lambda: memoryview(s).tobytes())
t(lambda: memoryview(s).strides)
t(lambda: b'b' in s)
t(lambda: b'b' in m)
t(lambda: 98 in m)
t(lambda: 300 in m)
t(lambda: 98.0 in m)
ba = bytearray(b'abcdef')
w = memoryview(ba)[1::2]
w[0] = 90
print(ba, w.tobytes(), w.readonly)
w[1:3] = b'XY'
print(ba)
w[::-1] = b'123'
print(ba)
w[::2] = memoryview(b'0123')[::3]
print(ba)


def a1():
    w[0] = 300


def a2():
    w[0] = 'a'


def a3():
    w[0:2] = b'abc'


def a4():
    s[0] = 1


def a5():
    w[0] = 2 ** 70


ba2 = bytearray(b'abcdef')


def a6():
    ba2[0:2] = s


def a7():
    ba2.extend(s)


t(a1)
t(a2)
t(a3)
t(a4)
t(a5)
t(a6)
t(a7)
print(ba[::2], bytes(ba)[::-2], ba.hex(), w.hex(), w.hex('-'))
print(s.tolist() == [97, 99, 101], [x for x in s], tuple(s), set(s) == {97, 99, 101}, {s: 1}.get(b'ace'))
t(lambda: bytes(w) == w)
t(lambda: len(m[::-1]))
t(lambda: bool(s))
t(lambda: bool(m[10:][::2]))
t(lambda: b'ace'.find(s))
t(lambda: b'ace'.replace(s, b''))
t(lambda: b'ace'.split(s))
t(lambda: bytes.fromhex(s.hex()))
t(lambda: list(reversed(s)))
t(lambda: list(zip(s, s[::-1])))
t(lambda: s[::-1][0])
t(lambda: s[::2][1])
t(lambda: s[::-1][::-1].tobytes())
t(lambda: memoryview(b'xyz')[::-1] == memoryview(b'zyx'))
