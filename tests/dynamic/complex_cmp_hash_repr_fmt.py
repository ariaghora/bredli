# Differential test: bool, isinstance, type, ==/!=, hash/dict/set interop, repr/str, format, f-strings, %

# Truthiness
for z in [0j, complex(-0.0, -0.0), complex(-0.0, 0.0), complex(0.0, -0.0), 1j, 1 + 0j, complex(float("nan"), 0.0)]:
    print(repr(z), bool(z), not z)

# isinstance & type
z = 1 + 2j
print(isinstance(z, complex), isinstance(z, (int, float, complex)), isinstance(z, (int, float)))
print(isinstance(1, complex), isinstance(1.5, complex), isinstance(True, complex))
print(type(z), type(z).__name__, type(z) is complex)
box = [z, 1, 1.5, "x"]
print([isinstance(v, complex) for v in box])

# Equality & inequality (including big int precision and NaN)
print(1 + 0j == 1, 1 + 0j == 1.0, 1 + 0j == True, 0j == 0, 0j == 0.0, 0j == False)
print(complex(-0.0, -0.0) == 0j, complex(-0.0, -0.0) == 0, complex(-0.0, 0.0) == 0.0)
print(1 + 1j == 1, 1 + 1j != 1, 1 + 2j == 1 + 2j, 1 + 2j != 1 + 3j)
print(1 + 0j == "1", 1j == "1j", 1j == None)
big_exact = 2**53
print(complex(big_exact, 0) == big_exact, complex(big_exact, 0) == big_exact + 1)
print(big_exact == complex(big_exact, 0), big_exact + 1 == complex(big_exact, 0))
nan = float("nan")
print(complex(nan, 0) == complex(nan, 0), complex(nan, 0) != complex(nan, 0))
print(complex(nan, 0) == 0, complex(0, nan) == 0, complex(0, nan) != 0)

# Hash agreement with int, bool, float, big int + dict/set interop
for n in [0, 1, -1, 42, -999999, True, False, 1.5, -2.25, 0.0, -0.0, float("inf"), float("-inf"), 10**22, -10**22, 2**100, -(2**100)]:
    cn = complex(n, 0)
    print(hash(cn) == hash(n), hash(cn))
print(hash(1 + 2j), hash(-3.5 + 4.25j), hash(0j), hash(1j), hash(-1j))

d = {1: "one", 1.5: "half", 10**22: "big10", 2**100: "big2", 1 + 2j: "cx"}
print(d[1 + 0j], d[1.5 + 0j], d[complex(10**22, 0)], d[complex(2**100, 0)], d[complex(1, 2)])
print(10**25 == complex(10**25, 0), 2**100 == complex(2**100, 0))
d[1 + 0j] = "ONE"
print(d[1], d[True], len(d))
s = {0, 0.0, False, 0j, complex(-0.0, -0.0), 1, 1.0, 1 + 0j, 1 + 2j}
print(len(s), 0j in s, 1 + 0j in s, 1 + 2j in s, 2 + 1j in s)

# repr / str edge cases
for z in [
    0j, complex(-0.0, 0.0), complex(-0.0, -0.0), complex(0.0, -0.0),
    1 + 2j, 1 - 2j, -1 + 2j, -1 - 2j, 1 + 0j, complex(1.0, -0.0),
    complex(1e16, 1e16), complex(0, 1e16), complex(0, -1e16),
    complex(float("inf"), float("inf")), complex(float("-inf"), float("-inf")),
    complex(0.0, nan), complex(-0.0, nan), complex(nan, 0.0), complex(nan, -0.0), complex(nan, nan),
]:
    print(repr(z), "|", str(z))

# format(), f-strings, % formatting
for val, spec in [
    (1 + 2j, ""), (1 + 2j, ".2f"), (0 + 2j, ".2f"), (1 - 2j, "+.2f"),
    (1 + 2j, "15.2f"), (1 + 2j, ">15.2f"), (1 + 2j, "<15.2f"), (1 + 2j, "^15.2f"),
    (1 + 2j, "10"), (0 + 2j, "10"), (1 + 2j, "<10"), (1 + 2j, "^10"),
    (0 + 2j, "+"), (1 + 2j, " "), (1 + 2j, "#.0f"),
    (1000 + 2000j, ",.1f"), (1000 + 2000j, "_.1f"),
    (1 + 2j, ".2e"), (1 + 2j, ".2E"), (1 + 2j, ".2g"), (1 + 2j, ".2G"), (1 + 2j, ".2F"), (1 + 2j, "n"),
    (complex(-0.0, 2.0), ".2f"), (complex(-0.0, 2.0), "10"),
    (complex(-0.0, -0.0), "z.1f"), (complex(-0.0, 2.0), "z"), (complex(0.0, -0.0), "z"),
    (1 + 2j, ".2"), (0 + 2j, ".2"), (1.5 + 2.5j, ".1"),
    (complex(float("inf"), nan), ".2f"), (complex(float("inf"), float("-inf")), ".2f"),
]:
    print(repr(spec), "->", repr(format(val, spec)))

w = 3 - 4j
print(f"{w}", f"{w:.2f}", f"{w:>12.1f}", f"{w!r}")
print("%s" % w, "%r" % w)

for fn in [
    lambda: format(1 + 2j, "015.2f"),
    lambda: format(1 + 2j, "=15.2f"),
    lambda: format(1 + 2j, "d"),
    lambda: format(1 + 2j, "%"),
    lambda: "%d" % (1 + 2j),
    lambda: "%f" % (1 + 2j),
]:
    try:
        fn()
        print("NO_ERROR")
    except Exception as e:
        print(type(e).__name__, str(e))
