# setattr / delattr with a constant name on receivers of a builtin static type, and getattr / hasattr of the data attributes of numbers
i = 3
b = True
f = 2.5
s = "ab"
xs = [1]
t = (1,)
d = {1: 2}
n = None
big = 2 ** 70


try:
    setattr(i, "x", 1)
except AttributeError as e:
    print(e)
try:
    delattr(i, "x")
except AttributeError as e:
    print(e)
try:
    setattr(i, "real", 1)
except AttributeError as e:
    print(e)
try:
    delattr(i, "denominator")
except AttributeError as e:
    print(e)
try:
    setattr(i, "bit_length", 1)
except AttributeError as e:
    print(e)
try:
    setattr(b, "imag", 1)
except AttributeError as e:
    print(e)
try:
    delattr(b, "conjugate")
except AttributeError as e:
    print(e)
try:
    setattr(f, "real", 1.0)
except AttributeError as e:
    print(e)
try:
    setattr(f, "numerator", 1)
except AttributeError as e:
    print(e)
try:
    delattr(f, "is_integer")
except AttributeError as e:
    print(e)
try:
    setattr(s, "x", 1)
except AttributeError as e:
    print(e)
try:
    setattr(s, "upper", 1)
except AttributeError as e:
    print(e)
try:
    delattr(s, "join")
except AttributeError as e:
    print(e)
try:
    setattr(xs, "append", 1)
except AttributeError as e:
    print(e)
try:
    delattr(xs, "nope")
except AttributeError as e:
    print(e)
try:
    setattr(t, "count", 1)
except AttributeError as e:
    print(e)
try:
    delattr(t, "x")
except AttributeError as e:
    print(e)
try:
    setattr(d, "keys", 1)
except AttributeError as e:
    print(e)
try:
    setattr(d, "x", 1)
except AttributeError as e:
    print(e)
try:
    setattr(n, "x", 1)
except AttributeError as e:
    print(e)
try:
    delattr(n, "real")
except AttributeError as e:
    print(e)
try:
    setattr(big, "numerator", 1)
except AttributeError as e:
    print(e)
try:
    delattr(big, "x")
except AttributeError as e:
    print(e)
print(getattr(i, "real"), getattr(i, "imag"), getattr(i, "numerator"), getattr(i, "denominator"))
print(getattr(b, "real"), getattr(f, "real"), getattr(f, "imag"), getattr(big, "real") == big)
print(getattr(i, "real", None), getattr(f, "imag", 5), hasattr(i, "real"), hasattr(f, "imag"), hasattr(b, "denominator"))
print(hasattr(i, "nope"), getattr(i, "nope", "dflt"))
