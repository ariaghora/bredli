# ord and chr: ASCII, Latin-1, BMP and astral code points; round trips; a Caesar cipher and a checksum
for c in "aZ09 é€日😀":
    print(c, ord(c), chr(ord(c)), chr(ord(c) + 1))
print(chr(65) + chr(0x263a) + chr(0x1F600), chr(0) == "\x00", len(chr(0)))
print(ord("a") - ord("A"), chr(ord("a") - 32))
shifted = ""
for ch in "hello, world":
    if "a" <= ch <= "z":
        shifted += chr((ord(ch) - ord("a") + 3) % 26 + ord("a"))
    else:
        shifted += ch
print(shifted)
total = 0
for ch in "checksum":
    total = (total * 31 + ord(ch)) % 1000003
print(total)
print(repr(chr(10)), repr(chr(127)), repr(chr(160)), repr(chr(233)), repr(chr(0x2028)), repr(chr(0x1F600)), repr(chr(0x200b)))
print(ord(chr(0x10FFFF)), ord("\x00"), chr(0x10FFFF) > chr(0xFFFF))
