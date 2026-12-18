# Differential test: native `cmath` module (CPython 3.15.3 parity)
import cmath
import cmath as cm
import math
from cmath import pi, e, tau, inf, infj, nan, nanj, exp, log, log10, sqrt, phase, polar, rect, isclose

def fmt_f(x):
    if math.isnan(x):
        return "nan"
    if math.isinf(x):
        return "+inf" if x > 0 else "-inf"
    if x == 0.0:
        return "-0.0" if math.copysign(1.0, x) < 0 else "+0.0"
    return repr(x)

def fmt_c(z):
    return "(" + fmt_f(z.real) + "," + fmt_f(z.imag) + ")"

def check_err(label, fn):
    try:
        r = fn()
        print("OK", label, repr(r))
    except Exception as ex:
        print("ERR", label, type(ex).__name__, str(ex))

# 1. Constants & imports
print("CONST", pi, e, tau, inf, infj, nan, nanj)
print("CONST_TYPES", type(pi).__name__, type(inf).__name__, type(infj).__name__, type(nan).__name__, type(nanj).__name__)
print("CONST_SIGNS", fmt_c(infj), fmt_c(nanj))
print("ALIAS", cm.pi == cmath.pi, getattr(cmath, "sin")(0) == 0j)
print("NAMES", cmath.sin.__name__, cmath.log.__name__, cmath.rect.__name__, cmath.isclose.__name__)

# 2. Polar / rectangular
for z in [0j, complex(-0.0, 0.0), complex(0.0, -0.0), complex(-0.0, -0.0),
          1+0j, -1+0j, complex(-1.0, -0.0), 1j, -1j, 3+4j, -3+4j, -3-4j, 3-4j,
          complex(1e308, 1e308), complex(inf, 1.0), complex(-inf, -1.0),
          complex(inf, nan), complex(nan, inf), complex(nan, 1.0)]:
    print("PHASE", fmt_c(z), fmt_f(phase(z)))
    r, phi = polar(z)
    print("POLAR", fmt_c(z), fmt_f(r), fmt_f(phi))

for r_in, phi in [(0.0, 0.0), (1.0, 0.0), (1.0, pi / 2), (2.5, -pi / 4), (-3.0, pi / 3), (5, 0), (True, False)]:
    print("RECT", r_in, phi, fmt_c(rect(r_in, phi)))

# 3. Finite values across all transcendental functions
finite_pts = [
    0j, complex(-0.0, 0.0), complex(0.0, -0.0), complex(-0.0, -0.0),
    1+0j, -1+0j, 0.5+0j, -0.5+0j, 2+0j, -2+0j,
    1j, -1j, 0.5j, -0.5j, 2j, -2j,
    0.5+0.5j, -0.5+0.5j, -0.5-0.5j, 0.5-0.5j,
    1.5+2.25j, -1.5+2.25j, -1.5-2.25j, 1.5-2.25j,
    3.0-4.0j, 0.9999999+1e-8j, 1e-320+1e-320j, 1e-320+0j, 0+1e-320j,
    1e200+1e200j, -1e200-1e200j, 1e308+1e308j,
]

unary_funcs = [
    ("acos", cmath.acos), ("acosh", cmath.acosh),
    ("asin", cmath.asin), ("asinh", cmath.asinh),
    ("atan", cmath.atan), ("atanh", cmath.atanh),
    ("cos", cmath.cos), ("cosh", cmath.cosh),
    ("exp", cmath.exp), ("log", cmath.log), ("log10", cmath.log10),
    ("sin", cmath.sin), ("sinh", cmath.sinh),
    ("sqrt", cmath.sqrt), ("tan", cmath.tan), ("tanh", cmath.tanh),
]

for fname, fn in unary_funcs:
    for z in finite_pts:
        try:
            r = fn(z)
            print("FIN", fname, fmt_c(z), fmt_c(r))
        except Exception as ex:
            print("FIN_ERR", fname, fmt_c(z), type(ex).__name__, str(ex))

# 4. Large-magnitude / near-overflow finite points
for label, fn in [
    ("exp_709.5", lambda: exp(709.5 + 1.0j)),
    ("exp_710_pi4", lambda: exp(710.0 + 0.7853981633974483j)),
    ("exp_neg1000", lambda: exp(-1000.0 + 1.0j)),
    ("cosh_710.47", lambda: cmath.cosh(710.47 + 0j)),
    ("cosh_710.5", lambda: cmath.cosh(710.5 + 0.7853981633974483j)),
    ("cosh_710.8", lambda: cmath.cosh(710.8 + 0.7853981633974483j)),
    ("sinh_710.5", lambda: cmath.sinh(710.5 + 0.7853981633974483j)),
    ("sinh_neg710.5", lambda: cmath.sinh(-710.5 + 0.7853981633974483j)),
    ("tanh_1000", lambda: cmath.tanh(1000.0 + 1.0j)),
    ("tanh_neg1000", lambda: cmath.tanh(-1000.0 + 2.0j)),
    ("atanh_near1", lambda: cmath.atanh(1.0 + 1e-200j)),
    ("atanh_near_neg1", lambda: cmath.atanh(-1.0 - 1e-200j)),
    ("atanh_huge", lambda: cmath.atanh(1e200 + 1e200j)),
]:
    print("LARGE", label, fmt_c(fn()))

# 5. Branch cuts (both sides of every cut with signed zeros)
cut_pts = [
    complex(-2.0, 0.0), complex(-2.0, -0.0),
    complex(2.0, 0.0), complex(2.0, -0.0),
    complex(0.0, 2.0), complex(-0.0, 2.0),
    complex(0.0, -2.0), complex(-0.0, -2.0),
    complex(-0.5, 0.0), complex(-0.5, -0.0),
    complex(0.5, 0.0), complex(0.5, -0.0),
]
for fname, fn in [("log", log), ("log10", log10), ("sqrt", sqrt),
                  ("asin", cmath.asin), ("acos", cmath.acos), ("atan", cmath.atan),
                  ("asinh", cmath.asinh), ("acosh", cmath.acosh), ("atanh", cmath.atanh)]:
    for z in cut_pts:
        print("CUT", fname, fmt_c(z), fmt_c(fn(z)))

# 6. Full 7x7 non-finite special-value grid for all 17 functions
grid = [-inf, -2.0, -0.0, 0.0, 2.0, inf, nan]
for fname, fn in unary_funcs:
    for x in grid:
        for y in grid:
            if math.isfinite(x) and math.isfinite(y):
                continue
            z = complex(x, y)
            try:
                r = fn(z)
                print("SP", fname, fmt_c(z), fmt_c(r))
            except Exception as ex:
                print("SP_ERR", fname, fmt_c(z), type(ex).__name__, str(ex))

for x in grid:
    for y in grid:
        if math.isfinite(x) and math.isfinite(y):
            continue
        try:
            r = rect(x, y)
            print("SP_RECT", fmt_f(x), fmt_f(y), fmt_c(r))
        except Exception as ex:
            print("SP_RECT_ERR", fmt_f(x), fmt_f(y), type(ex).__name__, str(ex))

# 7. log(z, base)
for z, b in [(100, 10), (8, 2), (1+1j, 2+3j), (1+1j, 1+1j), (-1, e), (0, 2), (0, 2+1j), (0, 1j),
             (1e308+1e308j, 2), (2, 1e308+1e308j), (inf, 2), (2, inf), (0, inf), (0, nan)]:
    print("LOG2", repr(z), repr(b), fmt_c(log(z, b)))

# 8. Classification & isclose
for z in [0j, 1+2j, inf, -inf, infj, -infj, complex(inf, 1), complex(1, -inf),
          nan, nanj, complex(nan, 1), complex(1, nan), complex(inf, nan), complex(nan, inf)]:
    print("CLS", fmt_c(complex(z)), cmath.isfinite(z), cmath.isinf(z), cmath.isnan(z))

print("ISCLOSE",
    isclose(1+2j, 1+2j),
    isclose(1+0j, 1+1e-10j),
    isclose(1+0j, 1+1e-8j),
    isclose(1+0j, 1+1e-8j, rel_tol=1e-7),
    isclose(0j, 1e-10j, abs_tol=1e-9),
    isclose(0j, 1e-8j, abs_tol=1e-9),
    isclose(a=3+4j, b=3+4j),
    isclose(3+4j, b=3+4j, rel_tol=0.0, abs_tol=0.0),
    isclose(1, 1, rel_tol=nan),
    isclose(1, 2, rel_tol=nan),
    isclose(1, 2, rel_tol=inf),
    isclose(0, 1, rel_tol=inf),
    isclose(complex(inf, 1), complex(inf, 1)),
    isclose(complex(inf, 1), complex(inf, 2)),
    isclose(nan, nan),
    isclose(complex(1.5e308, 1.5e308), complex(1.5e308, 1.4999999999e308)),
    isclose(1e308, -1e308, rel_tol=1e-9),
    isclose(1e308, -1e308, rel_tol=10.0),
)

# 9. Coercion: int, bool, float, big int, subclasses, __complex__, __float__, __index__
print("COERCE_BASIC", fmt_c(sqrt(4)), fmt_c(sqrt(-4)), fmt_c(sqrt(True)), fmt_c(sqrt(False)), fmt_c(sqrt(10**30)))

class SubC(complex):
    def __complex__(self):
        return 99 + 99j

class SubF(float):
    def __float__(self):
        return 99.0

class SubI(int):
    def __index__(self):
        return 99

class CustomC:
    def __complex__(self):
        return 3 + 4j

class CustomF:
    def __float__(self):
        return 2.5

class CustomI:
    def __index__(self):
        return 7

class BigI:
    def __index__(self):
        return 10**400

class BadC:
    def __complex__(self):
        return 1.0

class BadF:
    def __float__(self):
        return 1

class BadI:
    def __index__(self):
        return 1.5

print("COERCE_SUB", fmt_f(phase(SubC(1, 0))), fmt_f(phase(SubF(-1.0))), fmt_f(phase(SubI(-1))))
print("COERCE_DUNDER", fmt_f(phase(CustomC())), fmt_f(phase(CustomF())), fmt_f(phase(CustomI())), fmt_c(rect(CustomF(), CustomI())))

# 10. Error cases (ValueError, OverflowError, TypeError)
check_err("log_0", lambda: log(0))
check_err("log_neg0", lambda: log(-0.0))
check_err("log10_0", lambda: log10(0))
check_err("log_base0", lambda: log(2, 0))
check_err("log_base1", lambda: log(2, 1))
check_err("log_1_1", lambda: log(1, 1))
check_err("log_nan_0", lambda: log(nan, 0))
check_err("exp_1000", lambda: exp(1000))
check_err("exp_710", lambda: exp(710 + 1j))
check_err("sinh_1000", lambda: cmath.sinh(1000))
check_err("cosh_1000", lambda: cmath.cosh(1000))
check_err("sin_1000j", lambda: cmath.sin(1000j))
check_err("cos_1000j", lambda: cmath.cos(1000j))
check_err("atanh_1", lambda: cmath.atanh(1))
check_err("atanh_neg1", lambda: cmath.atanh(-1))
check_err("atan_1j", lambda: cmath.atan(1j))
check_err("atan_neg1j", lambda: cmath.atan(-1j))
check_err("polar_ovf", lambda: polar(complex(1.5e308, 1.5e308)))
check_err("big_ovf", lambda: cmath.sin(10**400))
check_err("rect_big_ovf", lambda: rect(10**400, 0))
check_err("bigi_ovf", lambda: phase(BigI()))
check_err("isclose_neg_rel", lambda: isclose(1, 1, rel_tol=-1))
check_err("isclose_neg_abs", lambda: isclose(1, 1, abs_tol=-1))
check_err("isclose_rel_complex", lambda: isclose(1, 1, rel_tol=1j))
check_err("isclose_abs_str", lambda: isclose(1, 1, abs_tol="x"))
check_err("sin_0args", lambda: cmath.sin())
check_err("sin_2args", lambda: cmath.sin(1, 2))
check_err("sin_kw", lambda: cmath.sin(z=1))
check_err("log_0args", lambda: log())
check_err("log_3args", lambda: log(1, 2, 3))
check_err("log_kw", lambda: log(z=1))
check_err("rect_1arg", lambda: rect(1))
check_err("rect_3args", lambda: rect(1, 2, 3))
check_err("rect_kw", lambda: rect(r=1, phi=0))
check_err("rect_cx", lambda: rect(1j, 0))
check_err("rect_subc", lambda: rect(SubC(1, 0), 0))
check_err("rect_customc", lambda: rect(CustomC(), 0))
check_err("rect_str", lambda: rect("a", 0))
check_err("sin_str", lambda: cmath.sin("a"))
check_err("sin_none", lambda: cmath.sin(None))
check_err("sin_badc", lambda: cmath.sin(BadC()))
check_err("sin_badf", lambda: cmath.sin(BadF()))
check_err("sin_badi", lambda: cmath.sin(BadI()))
check_err("isclose_0", lambda: isclose())
check_err("isclose_1", lambda: isclose(1))
check_err("isclose_3pos", lambda: isclose(1, 2, 3))
check_err("isclose_dup", lambda: isclose(1, 2, a=1))
check_err("isclose_miss_b", lambda: isclose(1, a=1))
check_err("isclose_bad_kw", lambda: isclose(1, 1, foo=1))
