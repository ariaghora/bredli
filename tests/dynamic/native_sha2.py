# The native core _sha2 (C in CPython) against python3's own digests, and Lib/random.py's use of it: seed(str).
from _sha2 import sha224, sha256, sha384, sha512

messages = [b"", b"abc", b"a" * 55, b"a" * 56, b"a" * 64, b"a" * 111, b"a" * 112, b"a" * 119, b"a" * 120, b"a" * 128, b"hello world" * 1000]
ctors = [("sha224", sha224), ("sha256", sha256), ("sha384", sha384), ("sha512", sha512)]
for label, ctor in ctors:
    for m in messages:
        print(label, len(m), ctor(m).hexdigest())
    h = ctor()
    h.update(b"ab")
    c = h.copy()
    h.update(b"c")
    print(label, h.hexdigest(), c.hexdigest(), ctor(b"ab").digest() == c.digest(), h.digest_size, h.block_size, h.name)
    print(h.digest())
    print(ctor(bytearray(b"abc")).hexdigest(), ctor(memoryview(b"abc")).hexdigest())
    try:
        ctor("abc")
    except TypeError as e:
        print("TypeError", e)
    try:
        h.update(5)
    except TypeError as e:
        print("TypeError", e)
