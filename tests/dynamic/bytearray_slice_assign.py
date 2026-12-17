# bytearray and memoryview slice assignment and deletion (CPython's bytearray_ass_subscript and memory_ass_sub)
def show(label: str, f) -> None:
    try:
        f()
        print(label, "ok")
    except Exception as e:
        print(label, type(e).__name__, e)


b = bytearray(b"abcdefgh")
b[1:3] = b"XYZW"
print(b)
b[1:5] = b""
print(b)
b[:0] = b"<<"
print(b)
b[len(b):] = b">>"
print(b)
b[2:4] = [65, 66, 67]
print(b)
b[1:1] = bytearray(b"__")
print(b)
b[:] = b"fresh"
print(b)
b[1:3] = b
print(b)
b[::2] = b"1234"
print(b)
b[::-1] = b"abcdefghi"[: len(b)]
print(b)
b[5:2] = b"+"
print(b)
b[::3] = b""
print(b)
c = bytearray(list(range(20)))
del c[3:6]
print(list(c))
del c[::4]
print(list(c))
del c[::-5]
print(list(c))
del c[100:]
del c[-3:]
print(list(c))
del c[:]
print(c)

d = bytearray(b"0123456789")
m = memoryview(d)
m[2:5] = b"abc"
print(d)
m[::3] = b"WXYZ"
print(d)
m[::-1] = b"9876543210"
print(d)
print(m.tolist())


def bad1() -> None:
    b[1:3] = 5


def bad2() -> None:
    b[1:3] = "ab"


def bad3() -> None:
    b[::2] = b"toolongvalue"


def bad4() -> None:
    b[1:3] = [1, 300]


def bad5() -> None:
    b[1:3] = [1, "x"]


def bad6() -> None:
    b[::0] = b"x"


def bad7() -> None:
    m[1:3] = b"abc"


def bad8() -> None:
    del m[1:3]


def bad9() -> None:
    memoryview(b"abc")[0:1] = b"x"


def bad10() -> None:
    m[1:3] = [1, 2]


def bad11() -> None:
    b[1:3] = None


def bad12() -> None:
    b[1:3] = 2.5


for n, f in enumerate([bad1, bad2, bad3, bad4, bad5, bad6, bad7, bad8, bad9, bad10, bad11, bad12]):
    show("bad%d" % (n + 1), f)
