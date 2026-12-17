# repr and str of strings: quote selection and escapes exactly as CPython, inside and outside containers
print(repr("plain"), repr("it's"), repr('say "hi"'), repr("both ' and \""), repr(""))
print(repr("a\nb\tc\\d\r"), repr("\x00\x01\x1f\x7f"), repr("\x80\x9f\xa0\xad"))
print(repr("éè"), repr("日本語"), repr("😀"), repr("​\u2028\u2029﻿"), repr("é"))
print(str("plain"), str("it's"), str(12), str(2.5), str(True), str(None), str([1, "a"]), str((1,)), str({"k": "v"}))
print(["it's", 'say "hi"', "\n"], ("\t",), {"\\": "\x00"})
print(repr(1), repr(-2.5), repr(True), repr(None), repr(1e100), repr(0.1), repr(10 ** 15 * 1.0))
print(repr(repr("x")), len(repr("'")), len(repr('"')), len(repr("'\"")))
print(repr([]), repr({}), repr(()), repr((1, 2)), repr([(), ((),)]))
