# the is* and case methods of str (isalpha isalnum isdecimal isdigit isnumeric isidentifier isupper islower istitle isprintable isspace
# isascii, title capitalize swapcase casefold upper lower) agree with python3 on every code point of the assigned planes: the
# tables in runtime/unicode_tables.h are generated from the installed python3 (tools/gen_unicode_tables.py). Each line of output
# is a checksum of one block of code points.
M = 1000000007


def mix(acc: int, v: int) -> int:
    return (acc * 1000003 + v) % M


def hs(acc: int, s: str) -> int:
    acc = mix(acc, len(s))
    for ch in s:
        acc = mix(acc, ord(ch))
    return acc


def flag(b: bool) -> int:
    if b:
        return 1
    return 0


def block(lo: int, hi: int) -> None:
    f = 0
    t = 0
    cap = 0
    sw = 0
    cf = 0
    up = 0
    lw = 0
    for i in range(lo, hi):
        if 0xD800 <= i < 0xE000:
            continue
        c = chr(i)
        f = mix(f, flag(c.isalpha()) + 2 * flag(c.isdecimal()) + 4 * flag(c.isdigit()) + 8 * flag(c.isnumeric()) + 16 * flag(c.isalnum()))
        f = mix(f, flag(c.isupper()) + 2 * flag(c.islower()) + 4 * flag(c.istitle()) + 8 * flag(c.isidentifier()) + 16 * flag(c.isprintable()) + 32 * flag(c.isspace()))
        f = mix(f, flag(c.isascii()))
        s2 = "a" + c
        s3 = "A" + c + "Σ"
        s4 = c + "b"
        t = hs(hs(hs(hs(t, c.title()), s2.title()), s3.title()), s4.title())
        cap = hs(hs(hs(hs(cap, c.capitalize()), s2.capitalize()), s3.capitalize()), s4.capitalize())
        sw = hs(hs(hs(hs(sw, c.swapcase()), s2.swapcase()), s3.swapcase()), s4.swapcase())
        cf = hs(hs(cf, c.casefold()), s4.casefold())
        up = hs(up, c.upper())
        lw = hs(hs(lw, c.lower()), s3.lower())
        f = mix(f, flag(s3.istitle()) + 2 * flag(s4.istitle()) + 4 * flag(s2.isupper()) + 8 * flag(s3.islower()) + 16 * flag(s4.isidentifier()) + 32 * flag(s2.isalnum()))
    print(lo, f, t, cap, sw, cf, up, lw)


lo = 0
while lo < 0x32400:
    block(lo, lo + 0x4000)
    lo += 0x4000
block(0xE0000, 0xE0200)
block(0xF0000, 0xF0010)
block(0x10FFF0, 0x110000)

print("hello wORLD it's".title(), "x1y".title(), "ǆ".title(), "ß".title(), "ΑΣ".lower(), "aΣ b".upper())
print("hello".capitalize(), "ǆx".capitalize(), "ÀB".swapcase(), "ß".casefold(), "İ".lower(), "ﬁ".upper())
print("abc".isalpha(), "".isalpha(), "a1".isalnum(), "²".isdigit(), "²".isdecimal(), "½".isnumeric(), "١".isdecimal())
print("Hello".istitle(), "HELLO".isupper(), "hello".islower(), "".isupper(), "1".isupper(), "_ab1".isidentifier(), "1ab".isidentifier(), "a b".isprintable(), "a\n".isprintable(), "".isprintable())
