class X:
    def __index__(self):
        return 255


def show(g):
    try:
        print(repr(g()))
    except Exception as e:
        print("EXC", type(e).__name__, e)


show(lambda: hex(255))
show(lambda: hex(-255))
show(lambda: hex(0))
show(lambda: hex(2**70))
show(lambda: hex(-(2**70)))
show(lambda: hex(True))
show(lambda: hex(1.0))
show(lambda: hex("a"))
show(lambda: hex(X()))
show(lambda: bin(10))
show(lambda: bin(-5))
show(lambda: bin(0))
show(lambda: bin(2**70))
show(lambda: bin(-(2**70)))
show(lambda: bin(False))
show(lambda: bin(2.0))
show(lambda: oct(8))
show(lambda: oct(-64))
show(lambda: oct(0))
show(lambda: oct(2**70))
show(lambda: oct(-(2**70)))
show(lambda: oct(None))
show(lambda: ascii("abc"))
show(lambda: ascii("hé"))
show(lambda: ascii("中文"))
show(lambda: ascii("\U0001f600"))
show(lambda: ascii(["\xe9", 1]))
show(lambda: ascii("it's"))
show(lambda: ascii(12))
show(lambda: ascii(None))
show(lambda: ascii(1.5))
show(lambda: ascii({"k\xe9": 1}))
show(lambda: ascii("\x7f\x80"))
show(lambda: ascii("a\nb"))
show(lambda: ascii(("\xe9",)))
print(hex(48879), bin(5) + oct(8), ascii("\xe9") + hex(16))
