# globals()['__doc__'] with a docstring of three literals, with escapes
'one line \'quoted\' ' "and\n  second" 'end'
x = 1
print(repr(globals()["__doc__"]))
d = globals()["__doc__"]
print(d is None, d == "x")
