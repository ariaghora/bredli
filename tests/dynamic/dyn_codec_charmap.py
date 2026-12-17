# codecs: the single-byte charmap codecs (cp1252 ...), utf-8-sig, the surrogatepass handler, the error handlers on a charmap codec and CPython's
# lookup errors, through codec names that are not literals (CPython 3.15.3 output)
def show(f, a, b, c):
    try:
        print(repr(f(a, b, c)))
    except Exception as e:
        print(type(e).__name__ + ': ' + str(e))


def enc(n, s, h):
    return s.encode(n, h)


def dec(n, b, h):
    return b.decode(n, h)


every = bytes([i for i in range(256)])
allbmp = ''.join([chr(i) for i in range(0x3000)])


def digest(n, x, y):
    d = dec(n, every, 'replace')
    e = enc(n, allbmp, 'ignore')
    return (len(d), sum([i * ord(c) for i, c in enumerate(d)]), len(e), sum([i * v for i, v in enumerate(e)]))


names = ['cp1252', 'windows-1252', '1252', 'CP1252', ' cp1252 ', 'cp-1252', 'cp 1252', 'cp_1252', 'iso8859-2', 'latin2', 'iso-8859-15',
         'koi8-r', 'koi8_u', 'mac-roman', 'macroman', 'cp437', 'cp850', 'cp866', 'cp037', 'cp500', 'cp875', 'cp1006', 'tis-620', 'hp-roman8',
         'palmos', 'mac-arabic', 'cp720', 'cp1125', 'kz1048', 'utf-8-sig', 'utf8-sig', 'UTF--8', 'utf.8', 'utf8mb4', 'nope', '', 'ascii',
         'US-ASCII', 'latin-1', 'l1', 'iso_8859_1', 'cp65001', 'hex', 'base64', 'rot13', 'rot_13', 'zlib', 'bz2', 'uu', 'undefined', 'mbcs']
for n in names:
    print('==', repr(n))
    show(digest, n, 0, 0)
    show(enc, n, 'a\xe9€', 'strict')
    show(dec, n, b'a\xe9\x80', 'strict')
handlers = ['strict', 'ignore', 'replace', 'backslashreplace', 'xmlcharrefreplace', 'surrogateescape', 'surrogatepass', 'nope']
text = 'a€bĀāc' + chr(0xDC80) + '\U0001f600'
text2 = 'x' + chr(0xDC80) + 'Ā'
for h in handlers:
    for n in ['cp1252', 'iso8859-2', 'cp037', 'ascii', 'latin-1', 'utf-8']:
        print('--', h, n)
        show(enc, n, text, h)
        show(enc, n, text2, h)
        show(enc, n, 'x' + chr(0xD800) + 'y', h)
        show(dec, n, b'a\x80\x81\x8d\x9fb\xff', h)
        show(dec, n, b'a\xed\xa0\x80b\xed\xb2\x80', h)
        show(dec, n, b'a\xed\xa0', h)
for n in ['utf-16-le', 'utf-16-be', 'utf-16', 'utf-32-le', 'utf-32-be', 'utf-32']:
    for h in ['strict', 'surrogatepass', 'ignore']:
        print('--', h, n)
        show(enc, n, 'a' + chr(0xD800), h)
        show(enc, n, 'a' + chr(0xD800) + chr(0xDC00) + chr(0xDFFF) + 'b', h)
        show(dec, n, enc(n, 'ab', 'strict') + b'\x00\xd8', h)
        show(dec, n, enc(n, 'ab', 'strict') + b'\x00\xd8\x00\x00', h)
        show(dec, n, enc(n, 'ab', 'strict') + b'\x00\xdc', h)
        show(dec, n, enc(n, 'ab', 'strict') + b'\x00\x00\xd8\x00', h)
for n in ['utf-8-sig', 'utf_8_sig', 'utf8-sig']:
    show(dec, n, b'\xef\xbb\xbfab', 'strict')
    show(dec, n, b'ab', 'strict')
    show(dec, n, b'\xef\xbb\xbf\xff', 'strict')
    show(dec, n, b'\xef\xbb\xbf\xef\xbb\xbfab', 'strict')
    show(dec, n, b'a\xff', 'strict')
    show(enc, n, 'ab€', 'strict')
    show(enc, n, '', 'strict')
    show(enc, n, 'a' + chr(0xDC80), 'strict')
    show(enc, n, 'a' + chr(0xDC80), 'surrogateescape')
show(enc, 5, 'a', 'strict')
show(dec, 5, b'a', 'strict')
show(enc, 'cp1252', 'a', 5)
show(dec, 'cp1252', b'a', 5)
show(enc, 'nope', 'a', 'nope')
show(enc, 'cp1252', 'a', 'nope')
show(enc, 'cp1252', '€', 'nope')
show(dec, 'cp1252', b'\x81', 'nope')
show(dec, 'cp1252', b'abc', 'nope')
