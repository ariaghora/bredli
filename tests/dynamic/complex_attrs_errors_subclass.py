# Differential test: .real/.imag/.conjugate(), error cases, match patterns, subclassing, custom dunder interop

# .real, .imag, .conjugate() on complex, int, bool, float, big int
z = 3 - 4j
print(z.real, z.imag, z.conjugate(), type(z.real).__name__, type(z.imag).__name__)
i = 7
b = True
f = 2.5
big = 10**25
print(i.real, i.imag, i.conjugate(), i.numerator, i.denominator)
print(b.real, b.imag, b.conjugate(), b.numerator, b.denominator)
print(f.real, f.imag, f.conjugate())
print(big.real == big, big.imag, big.conjugate() == big)
print(getattr(z, "real"), getattr(z, "imag"), hasattr(z, "real"), hasattr(z, "imag"), hasattr(z, "conjugate"), hasattr(z, "nope"))
vals_real = [1, 2.5, 3 + 4j, "a"]
print(vals_real[0].real, vals_real[1].real, vals_real[2].real, vals_real[2].imag, getattr(vals_real[0], "real", 9), getattr(vals_real[3], "real", 9))

# setattr / delattr on complex
for fn in [
    lambda: setattr(z, "real", 1.0),
    lambda: delattr(z, "imag"),
    lambda: setattr(z, "conjugate", 1),
    lambda: setattr(z, "nope", 1),
]:
    try:
        fn()
        print("NO_ERROR")
    except Exception as e:
        print(type(e).__name__, str(e))

# Disallowed operations on complex must raise TypeError
for fn in [
    lambda: (1 + 2j) < (3 + 4j),
    lambda: (1 + 2j) <= (3 + 4j),
    lambda: (1 + 2j) > 1,
    lambda: 1 >= (1 + 2j),
    lambda: (1 + 2j) // 2,
    lambda: 2 // (1 + 2j),
    lambda: (1 + 2j) % 2,
    lambda: 2 % (1 + 2j),
    lambda: divmod(1 + 2j, 2),
    lambda: divmod(2, 1 + 2j),
    lambda: int(1 + 2j),
    lambda: float(1 + 2j),
    lambda: round(1 + 2j),
    lambda: ~(1 + 2j),
    lambda: (1 + 2j) & 1,
    lambda: (1 + 2j) | 1,
    lambda: (1 + 2j) ^ 1,
    lambda: (1 + 2j) << 1,
    lambda: (1 + 2j) >> 1,
    lambda: (1 + 2j) + "a",
    lambda: "a" + (1 + 2j),
]:
    try:
        fn()
        print("NO_ERROR")
    except Exception as e:
        print(type(e).__name__, str(e))


# Match statement with complex literal patterns
def classify(x):
    match x:
        case 1 + 2j:
            return "1+2j"
        case -3j:
            return "-3j"
        case 1 - 2j:
            return "1-2j"
        case _:
            return "other"


print([classify(v) for v in [1 + 2j, -3j, 1 - 2j, 2 + 2j, 1]])


# Subclassing complex
class MyComplex(complex):
    def norm2(self):
        return self.real * self.real + self.imag * self.imag


mc = MyComplex(3, 4)
print(mc, repr(mc), type(mc).__name__, isinstance(mc, complex), isinstance(mc, MyComplex), issubclass(MyComplex, complex))
print(mc.real, mc.imag, mc.conjugate(), mc.norm2(), abs(complex(mc)), mc.__abs__(), bool(mc), hash(mc) == hash(3 + 4j))
print(mc + 1, 1 + mc, mc * 2j, mc == 3 + 4j, 3 + 4j == mc, format(mc, ".1f"))
print(type(complex(mc)).__name__, complex(mc))


# Custom class interacting with complex via reflected dunders
class Custom:
    def __radd__(self, other):
        return ("radd", other)

    def __eq__(self, other):
        return other == 1 + 2j


c = Custom()
print((1 + 2j) + c, (1 + 2j) == c, (2 + 3j) == c)
