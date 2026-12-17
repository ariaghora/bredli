# bytes % args (CPython's _PyBytes_FormatEx): %b %s %r %a %c %d %x %f, flags, widths, mappings, and the error texts
def show(label: str, f) -> None:
    try:
        print(label, f())
    except KeyError as e:
        print(label, "KeyError", e)
    except Exception as e:
        print(label, type(e).__name__, e)


print(b"a%d" % 7)
print(b"%s-%b" % (b"x", bytearray(b"yz")))
print(b"%5s|%-5s|%.2s" % (b"ab", b"cd", b"efgh"))
print(b"%r %a" % (b"q", "café"))
print(b"%c%c" % (65, b"B"))
print(b"%05d|%+d|% d|%x|%X|%#o|%#x" % (42, 42, 42, 255, 255, 8, 255))
print(b"%.3f|%8.2e|%g" % (3.14159, 12345.678, 0.5))
print(b"%(a)s=%(b)d" % {b"a": b"k", b"b": 3})
print(b"100%%" % ())
print(b"%*d|%-*d|" % (4, 1, 4, 2))
print(bytearray(b"%d items") % 3)
print(type(bytearray(b"%d") % 3).__name__, type(b"%d" % 3).__name__)
print(b"%s" % b"\xff\x00")
print(b"\xe9%d" % 1)
print(b"%d" % 2.9, b"%i" % True)
print(b"%x" % (2 ** 70))
print(b"%s" % memoryview(b"mv"))
print((b"%s" % b"a") + b"b")


def bad1() -> object:
    return b"%s" % 5


def bad2() -> object:
    return b"%s" % "text"


def bad3() -> object:
    return b"%c" % 300


def bad4() -> object:
    return b"%c" % b"ab"


def bad5() -> object:
    return b"%y" % 1


def bad6() -> object:
    return b"%d %d" % (1,)


def bad7() -> object:
    return b"%d" % (1, 2)


def bad8() -> object:
    return b"%(a)s" % (1,)


def bad9() -> object:
    return b"%d" % "x"


def bad10() -> object:
    return b"%" % ()


def bad11() -> object:
    return b"%x" % 1.5


def bad12() -> object:
    return b"%(a" % {b"a": 1}


def bad13() -> object:
    return b"%(zz)s" % {b"a": 1}


for n, f in enumerate([bad1, bad2, bad3, bad4, bad5, bad6, bad7, bad8, bad9, bad10, bad11, bad12, bad13]):
    show("bad%d" % (n + 1), f)
