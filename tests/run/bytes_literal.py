# bytes literals: escapes, raw bytes, indexing and concatenation.
b = b"abc"
print(b)
print(len(b), b[0], b + b"d", rb"\n", b"\x41\101\n", b"\xff"[0])
