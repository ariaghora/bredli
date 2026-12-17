# memoryview attributes, the TypeError text of bytes.find and friends, and the ValueError texts of bytes.fromhex
m = memoryview(b'abcdef')
print(m.nbytes, m.readonly, m.itemsize, m.ndim, m.shape, m.strides, m.contiguous, m.c_contiguous, m.f_contiguous)
m2 = memoryview(bytearray(b'xyz'))
print(m2.nbytes, m2.readonly, m2[1:].nbytes, m2[1:].readonly, m2[:0].shape, len(m2))
for f in [lambda: b'abc'.find('a'), lambda: b'abc'.count(1.5), lambda: b'abc'.index(None), lambda: b'abc'.rfind([1]), lambda: bytearray(b'a').find('a'), lambda: 'a' in b'abc', lambda: b'abc'.startswith('a'), lambda: b'abc'.replace('a', b'b'), lambda: b'abc'.split('a'), lambda: b'abc'.strip('a'), lambda: b'abc'.endswith(1), lambda: b'abc'.find(300), lambda: b'abc'.find(True)]:
    try:
        print(f())
    except (TypeError, ValueError) as e:
        print(type(e).__name__, e)
print(bytes.fromhex('00 ff 10'), bytes.fromhex('0aFF'), bytearray.fromhex('ab cd'))
for s in ['zz', '0', '0 1', 'g0', 'abc', 'a b c', ' 12 ', '1 2']:
    try:
        print(bytes.fromhex(s))
    except ValueError as e:
        print(e)
