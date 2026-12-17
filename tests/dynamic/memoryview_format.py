# memoryview.format is 'B' (an attribute load, not a call); str.format is still a bound method
def t(label, f):
    try:
        print(label, repr(f()))
    except Exception as e:
        print(label, type(e).__name__ + ': ' + str(e))


def g(v):
    return v.format(1)


print(g('a{}b'))
vals = ['x{}', memoryview(b'ab'), [1]]
print(vals[0].format(3))
t('list.format', lambda: vals[2].format(3))
print(hasattr(vals[0], 'format'), hasattr(vals[1], 'format'), hasattr(vals[2], 'format'))
print(getattr(vals[1], 'format'))
f = vals[0].format
print(f(7))
print(vals[1].format)
t('mv fmt', lambda: memoryview(b'ab').format)
t('mv fmt2', lambda: memoryview(bytearray(b'ab')).format)
t('mv fmt3', lambda: memoryview(b'ab')[1:].format)
m = memoryview(b'xyz')
print(m.format, m.itemsize)
