# Differential test: complex literals, constructor, string parsing, dunder hooks, eval


def def_param(z=1j, w=-2.5j):
    return z + w


# Imaginary literals (lowercase j, uppercase J, underscores, exponents, leading zeros, dot forms)
lits = [1j, 0j, 001j, 3.5j, 1e-2j, 1_000j, .5j, 1.j, 1J, 3.5J, 1.5e+2J, 1 + 2j, 1 - 2j, -3j, +3j, (1 + 2j), -(1 + 2j), +(1 + 2j)]
for v in lits:
    print(repr(v), type(v).__name__)

z_ann: complex = 1 + 2j
print(z_ann, def_param(), def_param(3j))

# Constructor: positional & keyword arguments
print(complex(), complex(3), complex(True), complex(2.5), complex(10**20))
print(complex(1, 2), complex(1.5, -2.5), complex(True, False), complex(10**20, -10**20))
print(complex(1j, 2j), complex(1 + 2j, 3 + 4j), complex(1, 2j))
print(complex(real=1, imag=2), complex(imag=2), complex(real=3.5), complex(1, imag=4))

# String parsing
strs = [
    "1+2j", " -3.5j ", "nan", "inf", "-inf", "infj", "-infj", "nanj",
    "1+nanj", "1-infj", "(1+2j)", " ( 1+2j ) ", "j", "+j", "-j",
    "1+j", "1-j", "1+0j", "1_000+2_000j", "1e+2-3e-1j", ".5+.5j", "1.+2.j",
    "INFINITY", "-Infinityj", "NaN-NaNj", "0", "-0.0", "(-0.0-0.0j)",
]
for s in strs:
    print(repr(s), "->", repr(complex(s)))


# Dunder hooks: __complex__, __float__, __index__
class HasComplex:
    def __complex__(self):
        return 3 + 4j


class HasFloat:
    def __float__(self):
        return 2.5


class HasIndex:
    def __index__(self):
        return 7


class BadComplex:
    def __complex__(self):
        return 5


print(complex(HasComplex()), complex(HasFloat()), complex(HasIndex()))
print(complex(1, HasFloat()), complex(1, HasIndex()), complex(HasComplex(), 2))

for fn in [
    lambda: complex(BadComplex()),
    lambda: complex(1, HasComplex()),
    lambda: complex("bad"),
    lambda: complex(""),
    lambda: complex(" 1 + 2j "),
    lambda: complex("((1+2j))"),
    lambda: complex("(1+2j"),
    lambda: complex("1+2j)"),
    lambda: complex("1_j"),
    lambda: complex("0x1j"),
    lambda: complex("1+2j", 3),
    lambda: complex(1, "2"),
    lambda: complex("1+2j", imag=0),
    lambda: complex(real="1+2j"),
    lambda: complex(1, 2, 3),
    lambda: complex(foo=1),
    lambda: complex(1, real=2),
    lambda: complex(10**400, 0),
    lambda: complex(0, 10**400),
]:
    try:
        fn()
        print("NO_ERROR")
    except Exception as e:
        print(type(e).__name__, str(e))

# eval() support for complex literals
print(eval("1 + 2j"), eval("3.5J"), eval("-0.5j * 4"))
