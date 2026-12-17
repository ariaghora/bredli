# setattr / delattr on builtin values (a receiver of unknown type and a computed name): CPython's AttributeError texts per type
vals = [3, True, 2.5, "ab", [1], (1,), {1: 2}, None, 2 ** 70]
names = ["x", "real", "imag", "numerator", "denominator", "append", "upper", "keys", "count", "bit_length", "conjugate", "is_integer", "join", "get", "index", "sort"]
for v in vals:
    for n in names:
        try:
            setattr(v, n, 1)
            print(type(v).__name__, "set ok", n)
        except AttributeError as e:
            print(type(v).__name__, "set", n, e)
        try:
            delattr(v, n)
            print(type(v).__name__, "del ok", n)
        except AttributeError as e:
            print(type(v).__name__, "del", n, e)
